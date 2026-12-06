"""Onchain report attestation via the Solana Memo program.

After producing a report, the agent can anchor its SHA-256 hash on
Solana (devnet by default) as a memo transaction. Anyone can later
recompute the hash of the report JSON and check it against the memo,
proving the report existed in this exact form at that slot — the
"grounded, traceable" requirement made verifiable onchain.

Implemented with zero third-party dependencies: a compact pure-Python
Ed25519 (RFC 8032) signer and legacy transaction serialization.
"""

from __future__ import annotations

import hashlib
import json
import time

import requests

from .config import Config
from .evidence import utcnow_iso
from .httpclient import USER_AGENT
from .solana_rpc import b58decode, b58encode

MEMO_PROGRAM = "MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"

# ------------------------------------------------------------- Ed25519 core
_Q = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493


def _inv(x: int) -> int:
    return pow(x, _Q - 2, _Q)


_D = (-121665 * _inv(121666)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * _inv(_D * y * y + 1)
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x % 2 != 0:
        x = _Q - x
    return x


_BY = (4 * _inv(5)) % _Q
_B = (_xrecover(_BY), _BY)


def _edwards(P, Q):
    x1, y1 = P
    x2, y2 = Q
    denom = _inv(1 + _D * x1 * x2 * y1 * y2)
    x3 = (x1 * y2 + x2 * y1) * denom % _Q
    denom2 = _inv(1 - _D * x1 * x2 * y1 * y2)
    y3 = (y1 * y2 + x1 * x2) * denom2 % _Q
    return x3, y3


def _scalarmult(P, e: int):
    if e == 0:
        return (0, 1)
    Q = _scalarmult(P, e // 2)
    Q = _edwards(Q, Q)
    if e & 1:
        Q = _edwards(Q, P)
    return Q


def _encode_int(y: int) -> bytes:
    return y.to_bytes(32, "little")


def _encode_point(P) -> bytes:
    x, y = P
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _hint(m: bytes) -> int:
    h = hashlib.sha512(m).digest()
    return int.from_bytes(h, "little")


def ed25519_publickey(seed: bytes) -> bytes:
    h = hashlib.sha512(seed).digest()
    a = 2**254 + sum(2**i * ((h[i // 8] >> (i % 8)) & 1) for i in range(3, 254))
    return _encode_point(_scalarmult(_B, a))


def ed25519_sign(seed: bytes, message: bytes) -> bytes:
    h = hashlib.sha512(seed).digest()
    a = 2**254 + sum(2**i * ((h[i // 8] >> (i % 8)) & 1) for i in range(3, 254))
    pk = _encode_point(_scalarmult(_B, a))
    r = _hint(h[32:64] + message) % _L
    R = _scalarmult(_B, r)
    S = (r + _hint(_encode_point(R) + pk + message) * a) % _L
    return _encode_point(R) + _encode_int(S)


# --------------------------------------------------------- tx serialization

def _compact_u16(n: int) -> bytes:
    out = bytearray()
    while True:
        byte = n & 0x7F
        n >>= 7
        if n:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def build_memo_tx(fee_payer: bytes, blockhash: bytes, memo: bytes) -> bytes:
    """Serialize an unsigned legacy tx carrying one Memo instruction."""
    memo_program = b58decode(MEMO_PROGRAM)
    accounts = [fee_payer, memo_program]
    header = bytes([1, 0, 1])  # 1 signer, 0 readonly-signed, 1 readonly-unsigned
    message = bytearray()
    message += header
    message += _compact_u16(len(accounts))
    for acct in accounts:
        message += acct
    message += blockhash
    message += _compact_u16(1)  # one instruction
    message += bytes([1])  # program id index (memo program)
    message += _compact_u16(0)  # no accounts for the memo instruction
    message += _compact_u16(len(memo))
    message += memo
    return bytes(message)


def sign_tx(seed: bytes, message: bytes) -> bytes:
    signature = ed25519_sign(seed, message)
    return _compact_u16(1) + signature + message


# -------------------------------------------------------------- RPC helpers

def _rpc(url: str, method: str, params: list, timeout: float = 20.0):
    resp = requests.post(
        url,
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/json"},
        timeout=timeout,
    )
    resp.raise_for_status()
    body = resp.json()
    if "error" in body:
        raise RuntimeError(f"RPC error: {body['error']}")
    return body.get("result")


def load_keypair(path: str) -> tuple[bytes, bytes]:
    """Load a Solana keypair. Returns (seed, pubkey).

    Accepted formats:
    - Solana CLI JSON: array of 64 ints (seed || pubkey)
    - {"secret_b58": "<base58 of 64-byte secret or 32-byte seed>",
       "public": "<base58 pubkey>"}
    - {"secretKey": [64 ints]}
    The derived pubkey is always checked against the stored one.
    """
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    stored_pubkey: bytes | None = None
    if isinstance(raw, list):
        data = bytes(raw)
    elif isinstance(raw, dict) and "secret_b58" in raw:
        data = b58decode(raw["secret_b58"])
        if raw.get("public"):
            stored_pubkey = b58decode(raw["public"])
    elif isinstance(raw, dict) and "secretKey" in raw:
        data = bytes(raw["secretKey"])
    else:
        raise ValueError("unrecognized keypair format")
    if len(data) == 64:
        seed, pubkey = data[:32], data[32:]
    elif len(data) == 32:
        seed, pubkey = data, ed25519_publickey(data)
    else:
        raise ValueError(f"expected 32- or 64-byte secret, got {len(data)}")
    if ed25519_publickey(seed) != pubkey:
        raise ValueError("keypair pubkey does not match seed-derived pubkey")
    if stored_pubkey is not None and stored_pubkey != pubkey:
        raise ValueError("stored public key does not match secret")
    return seed, pubkey


def attest_report(
    cfg: Config,
    report: dict,
    report_sha256: str,
    keypair_path: str,
    cluster_rpc: str | None = None,
) -> dict:
    """Anchor the report hash on Solana via a Memo transaction."""
    rpc_url = cluster_rpc or cfg.solana_devnet_rpc
    seed, pubkey = load_keypair(keypair_path)
    token = report.get("token") or {}
    scoring = report.get("scoring") or {}
    memo_text = (
        f"longtail-dd v1 sha256={report_sha256} "
        f"token={token.get('mint') or token.get('coingecko_id')} "
        f"score={scoring.get('risk_score')} band={scoring.get('band')} "
        f"ts={report.get('generated_at')}"
    )
    blockhash_res = _rpc(rpc_url, "getLatestBlockhash", [{"commitment": "confirmed"}])
    blockhash = b58decode(blockhash_res["value"]["blockhash"])
    message = build_memo_tx(pubkey, blockhash, memo_text.encode("utf-8"))
    signed = sign_tx(seed, message)
    import base64

    tx_sig = _rpc(
        rpc_url,
        "sendTransaction",
        [base64.b64encode(signed).decode(), {"encoding": "base64", "preflightCommitment": "confirmed"}],
    )
    # confirm
    status = None
    for _ in range(15):
        time.sleep(2)
        res = _rpc(rpc_url, "getSignatureStatuses", [[tx_sig], {"searchTransactionHistory": True}])
        value = (res or {}).get("value") or [None]
        if value and value[0]:
            status = value[0]
            if status.get("confirmationStatus") in ("confirmed", "finalized"):
                break
            if status.get("err"):
                break
    return {
        "cluster_rpc": rpc_url,
        "signer": b58encode(pubkey),
        "memo": memo_text,
        "report_sha256": report_sha256,
        "tx_signature": tx_sig,
        "explorer_url": f"https://explorer.solana.com/tx/{tx_sig}?cluster=devnet"
        if "devnet" in rpc_url
        else f"https://explorer.solana.com/tx/{tx_sig}",
        "confirmation": (status or {}).get("confirmationStatus"),
        "error": (status or {}).get("err"),
        "attested_at": utcnow_iso(),
    }
