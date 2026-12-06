"""Solana JSON-RPC client (read path) with endpoint fallback.

Reads used:
- ``getAccountInfo`` (base64)  -> parse the SPL mint account:
  mint authority, freeze authority, supply, decimals, token program.
- ``getTokenLargestAccounts``  -> holder concentration.
- ``getTokenSupply``           -> supply cross-check.
- ``getLatestBlockhash``       -> attestation transactions.

SPL mint layout (82-byte base, shared by Token and Token-2022):
  0..4   mint_authority tag (u32 LE: 0 = None, 1 = Some)
  4..36  mint_authority pubkey
  36..44 supply (u64 LE)
  44     decimals (u8)
  45     is_initialized (bool)
  46..50 freeze_authority tag (u32 LE)
  50..82 freeze_authority pubkey
"""

from __future__ import annotations

import base64
import struct
import time

import requests

from .config import Config
from .evidence import EvidenceLog
from .httpclient import USER_AGENT

TOKEN_PROGRAM = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
TOKEN_2022_PROGRAM = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"

_B58_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58encode(data: bytes) -> str:
    if not data:
        return ""
    zeros = len(data) - len(data.lstrip(b"\x00"))
    n = int.from_bytes(data, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)
        out = _B58_ALPHABET[r] + out
    return "1" * zeros + out


def b58decode(text: str) -> bytes:
    n = 0
    for ch in text:
        n = n * 58 + _B58_ALPHABET.index(ch)
    zeros = len(text) - len(text.lstrip("1"))
    body = n.to_bytes((n.bit_length() + 7) // 8, "big") if n > 0 else b""
    return b"\x00" * zeros + body


def is_valid_pubkey(text: str) -> bool:
    try:
        return len(b58decode(text)) == 32
    except (ValueError, IndexError):
        return False


def parse_mint_account(data: bytes) -> dict:
    """Parse the 82-byte SPL mint base layout."""
    if len(data) < 82:
        raise ValueError(f"mint account too short: {len(data)} bytes")
    mint_auth_tag = struct.unpack_from("<I", data, 0)[0]
    mint_authority = b58encode(data[4:36]) if mint_auth_tag == 1 else None
    supply_raw = struct.unpack_from("<Q", data, 36)[0]
    decimals = data[44]
    is_initialized = data[45] != 0
    freeze_auth_tag = struct.unpack_from("<I", data, 46)[0]
    freeze_authority = b58encode(data[50:82]) if freeze_auth_tag == 1 else None
    return {
        "mint_authority": mint_authority,
        "freeze_authority": freeze_authority,
        "supply_raw": supply_raw,
        "decimals": decimals,
        "is_initialized": is_initialized,
        "has_extensions": len(data) > 82,
    }


class SolanaRPC:
    def __init__(self, cfg: Config, log: EvidenceLog):
        self.cfg = cfg
        self.log = log
        self._calls_made = 0

    def _pace(self) -> None:
        """Space RPC calls: public endpoints throttle burst traffic hard
        (observed: 403/429 after 1-2 rapid calls from one IP)."""
        if self._calls_made > 0:
            time.sleep(2.0)
        self._calls_made += 1

    def call(self, method: str, params: list, urls: list[str] | None = None):
        """JSON-RPC call with endpoint fallback. Returns (result, evidence).

        Two passes: full params, then (for methods some providers reject
        with config params) bare params. A 429 earns one spaced retry on
        the same endpoint before moving on — public RPCs rate-limit in
        bursts, and a single retry usually lands.
        """
        endpoints = urls or self.cfg.solana_rpc_urls
        self._pace()
        last_ev = None
        param_variants = [params]
        if params and isinstance(params[-1], dict):
            param_variants.append(params[:-1])
        for variant_idx, variant in enumerate(param_variants):
            for url in endpoints:
                for attempt in range(3):
                    payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": variant}
                    try:
                        resp = requests.post(
                            url,
                            json=payload,
                            headers={"User-Agent": USER_AGENT, "Content-Type": "application/json"},
                            timeout=self.cfg.http_timeout,
                        )
                        if resp.status_code == 429:
                            last_ev = self.log.add(
                                "solana-rpc", f"{url} {method}", 429, False,
                                "rate limited" + ("; backing off" if attempt < 2 else ""),
                            )
                            if attempt < 2:
                                time.sleep(8)
                                continue
                            break
                        if resp.status_code >= 400:
                            last_ev = self.log.add(
                                "solana-rpc", f"{url} {method}", resp.status_code, False,
                                f"HTTP {resp.status_code}",
                            )
                            break
                        body = resp.json()
                        if "error" in body:
                            last_ev = self.log.add(
                                "solana-rpc", f"{url} {method}", resp.status_code, False,
                                f"RPC error: {body['error'].get('message', 'unknown')}",
                            )
                            break
                        ev = self.log.add("solana-rpc", f"{url} {method}", resp.status_code, True)
                        return body.get("result"), ev
                    except requests.RequestException as exc:
                        last_ev = self.log.add(
                            "solana-rpc", f"{url} {method}", None, False,
                            f"transport error: {type(exc).__name__}",
                        )
                        break
            if variant_idx == 0 and len(param_variants) > 1:
                continue
        return None, last_ev

    def mint_info(self, mint: str):
        """Return (parsed_mint_dict | None, evidence)."""
        result, ev = self.call(
            "getAccountInfo", [mint, {"encoding": "base64", "commitment": "confirmed"}]
        )
        if not result or not result.get("value"):
            return None, ev
        value = result["value"]
        data_field = value.get("data")
        if isinstance(data_field, list) and data_field:
            raw = base64.b64decode(data_field[0])
        elif isinstance(data_field, str):
            # bare-params fallback returns base58-encoded data
            raw = b58decode(data_field)
        else:
            return None, ev
        try:
            parsed = parse_mint_account(raw)
        except ValueError:
            return None, ev
        parsed["owner_program"] = value.get("owner")
        parsed["is_token_2022"] = value.get("owner") == TOKEN_2022_PROGRAM
        parsed["slot"] = (result.get("context") or {}).get("slot")
        return parsed, ev

    def largest_accounts(self, mint: str):
        result, ev = self.call("getTokenLargestAccounts", [mint, {"commitment": "confirmed"}])
        if not result:
            return None, ev
        return result.get("value"), ev

    def token_supply(self, mint: str):
        result, ev = self.call("getTokenSupply", [mint, {"commitment": "confirmed"}])
        if not result:
            return None, ev
        return result.get("value"), ev
