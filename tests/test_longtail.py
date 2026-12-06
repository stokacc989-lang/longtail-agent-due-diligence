"""Unit tests for the pure logic: mint parsing, signals, scoring,
ed25519 signing, tx serialization, report rendering.

Run: python -m pytest tests/ -q   (or: python -m unittest discover tests)
"""

import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from longtail import signals as sig
from longtail.attest import build_memo_tx, ed25519_publickey, ed25519_sign, sign_tx
from longtail.evidence import report_hash
from longtail.report import render_markdown
from longtail.scoring import score_signals
from longtail.solana_rpc import b58decode, b58encode, is_valid_pubkey, parse_mint_account


def make_mint(mint_auth=None, freeze_auth=None, supply=1_000_000_000_000, decimals=6):
    data = bytearray(82)
    if mint_auth:
        struct.pack_into("<I", data, 0, 1)
        data[4:36] = b58decode(mint_auth)
    struct.pack_into("<Q", data, 36, supply)
    data[44] = decimals
    data[45] = 1
    if freeze_auth:
        struct.pack_into("<I", data, 46, 1)
        data[50:82] = b58decode(freeze_auth)
    return bytes(data)


USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
AUTH = "11111111111111111111111111111111"  # system program as a stand-in authority


class TestBase58(unittest.TestCase):
    def test_roundtrip(self):
        raw = bytes(range(32))
        self.assertEqual(b58decode(b58encode(raw)), raw)

    def test_valid_pubkey(self):
        self.assertTrue(is_valid_pubkey(USDC_MINT))
        self.assertFalse(is_valid_pubkey("not-a-pubkey!!"))
        self.assertFalse(is_valid_pubkey("abc"))


class TestMintParse(unittest.TestCase):
    def test_revoked_authorities(self):
        parsed = parse_mint_account(make_mint())
        self.assertIsNone(parsed["mint_authority"])
        self.assertIsNone(parsed["freeze_authority"])
        self.assertEqual(parsed["supply_raw"], 1_000_000_000_000)
        self.assertEqual(parsed["decimals"], 6)
        self.assertTrue(parsed["is_initialized"])

    def test_active_authorities(self):
        parsed = parse_mint_account(make_mint(mint_auth=AUTH, freeze_auth=AUTH))
        self.assertEqual(parsed["mint_authority"], AUTH)
        self.assertEqual(parsed["freeze_authority"], AUTH)

    def test_too_short(self):
        with self.assertRaises(ValueError):
            parse_mint_account(b"\x00" * 10)

    def test_base58_data_shape(self):
        # bare-params getAccountInfo returns base58 string data, not [b64, enc]
        raw = make_mint(mint_auth=AUTH)
        parsed = parse_mint_account(b58decode(b58encode(raw)))
        self.assertEqual(parsed["mint_authority"], AUTH)


class TestSignals(unittest.TestCase):
    def test_mint_authority_active_scores_max(self):
        mint = {"mint_authority": AUTH}
        s = sig.sig_mint_authority(mint, False, ["E1"])
        self.assertEqual(s.points, 15.0)
        self.assertEqual(s.verdict, "ACTIVE")

    def test_mint_authority_stablecoin_context_halves(self):
        s = sig.sig_mint_authority({"mint_authority": AUTH}, True, ["E1"])
        self.assertEqual(s.points, 7.5)

    def test_holder_concentration(self):
        largest = [{"uiAmount": 500.0}] + [{"uiAmount": 10.0}] * 19
        s = sig.sig_holder_concentration(largest, 1000.0, ["E2"])
        # top10 = 500 + 9*10 = 590 -> 59% -> CONCENTRATED (9 pts)
        self.assertEqual(s.points, 9.0)
        self.assertEqual(s.verdict, "CONCENTRATED")

    def test_holder_unavailable(self):
        s = sig.sig_holder_concentration(None, None, [])
        self.assertFalse(s.available)

    def test_liquidity_depth_bands(self):
        self.assertEqual(sig.sig_liquidity_depth(6_000_000, 3, []).points, 0.0)
        self.assertEqual(sig.sig_liquidity_depth(100_000, 1, []).points, 10.0)
        self.assertEqual(sig.sig_liquidity_depth(10_000, 1, []).points, 15.0)

    def test_volume_dead(self):
        s = sig.sig_volume_health(100.0, 1_000_000.0, [])
        self.assertEqual(s.verdict, "DEAD")

    def test_volatility_calm(self):
        prices = [(i, 100.0 + (i % 3)) for i in range(30)]
        s = sig.sig_volatility(prices, [])
        self.assertTrue(s.available)
        self.assertEqual(s.verdict, "CALM")

    def test_fdv_overhang(self):
        s = sig.sig_fdv_overhang(10_000_000.0, 1_000_000.0, [])
        self.assertEqual(s.points, 5.0)


class TestScoring(unittest.TestCase):
    def test_all_safe_scores_zero(self):
        signals = [
            sig.sig_mint_authority({"mint_authority": None}, False, []),
            sig.sig_freeze_authority({"freeze_authority": None}, False, []),
        ]
        result = score_signals(signals)
        self.assertEqual(result["risk_score"], 0.0)
        self.assertEqual(result["band"], "LOW RISK")

    def test_coverage_disclosed(self):
        signals = [
            sig.sig_mint_authority({"mint_authority": AUTH}, False, []),  # 15/15
            sig.sig_holder_concentration(None, None, []),  # unavailable
        ]
        result = score_signals(signals)
        self.assertEqual(result["risk_score"], 100.0)
        self.assertEqual(result["coverage_pct"], 50.0)

    def test_no_data(self):
        result = score_signals([sig.sig_holder_concentration(None, None, [])])
        self.assertIsNone(result["risk_score"])


class TestEd25519(unittest.TestCase):
    def test_rfc8032_vector(self):
        seed = bytes.fromhex(
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
        )
        pk = ed25519_publickey(seed)
        self.assertEqual(
            pk.hex(),
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
        )
        signature = ed25519_sign(seed, b"")
        self.assertEqual(
            signature.hex(),
            "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
            "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b",
        )


class TestMemoTx(unittest.TestCase):
    def test_build_and_sign(self):
        seed = bytes.fromhex(
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
        )
        pubkey = ed25519_publickey(seed)
        blockhash = bytes(32)
        message = build_memo_tx(pubkey, blockhash, b"longtail-dd test")
        # header: 1 signer, 0 readonly-signed, 1 readonly-unsigned
        self.assertEqual(message[:3], bytes([1, 0, 1]))
        signed = sign_tx(seed, message)
        # compact-u16(1) + 64-byte signature + message
        self.assertEqual(signed[0], 1)
        self.assertEqual(len(signed), 1 + 64 + len(message))
        self.assertTrue(signed.endswith(b"longtail-dd test"))


class TestNormalizePools(unittest.TestCase):
    def test_empty_payload_top_pool_none(self):
        from longtail.agent import normalize_pools

        out = normalize_pools(None)
        self.assertIsNone(out["top_pool"])
        # regression: (pools.get("top_pool") or {}) must not crash
        self.assertIsNone((out.get("top_pool") or {}).get("address"))

    def test_pools_sorted_by_reserve(self):
        from longtail.agent import normalize_pools

        payload = {"data": [
            {"attributes": {"address": "A", "name": "A/SOL", "reserve_in_usd": "100",
                            "pool_created_at": "2026-01-02T00:00:00Z",
                            "volume_usd": {"h24": "10"}}},
            {"attributes": {"address": "B", "name": "B/SOL", "reserve_in_usd": "5000",
                            "pool_created_at": "2026-01-01T00:00:00Z",
                            "volume_usd": {"h24": "20"}}},
        ]}
        out = normalize_pools(payload)
        self.assertEqual(out["top_pool"]["address"], "B")
        self.assertEqual(out["total_reserve_usd"], 5100.0)
        self.assertEqual(out["oldest_pool_created_at"], "2026-01-01T00:00:00Z")


class TestNormalizeCgHolders(unittest.TestCase):
    def test_live_analyst_shape(self):
        from longtail.agent import DueDiligenceAgent

        # Shape verified live against pro-api top_holders (2026-12-06):
        # data is a dict whose attributes.holders is the holder list.
        payload = {"data": {"id": "solana_X", "type": "top_holder",
                            "attributes": {"holders": [
                                {"rank": 1, "address": "A", "amount": "300.5",
                                 "percentage": "30.05", "value": "1"},
                                {"rank": 2, "address": "B", "amount": "100",
                                 "percentage": "10.0", "value": "1"},
                            ]}}}
        out = DueDiligenceAgent._normalize_cg_holders(payload, 1000.0)
        self.assertEqual(out, [{"uiAmount": 300.5}, {"uiAmount": 100.0}])

    def test_legacy_list_shape_and_percentage_fallback(self):
        from longtail.agent import DueDiligenceAgent

        payload = {"data": [{"attributes": {"percentage": "25.0"}}]}
        out = DueDiligenceAgent._normalize_cg_holders(payload, 200.0)
        self.assertEqual(out, [{"uiAmount": 50.0}])
        self.assertIsNone(DueDiligenceAgent._normalize_cg_holders(None, 200.0))
        self.assertIsNone(DueDiligenceAgent._normalize_cg_holders({"data": {}}, 200.0))


class TestKeypairFormats(unittest.TestCase):
    def test_cli_and_b58_formats(self):
        import json as _json
        import tempfile

        from longtail.attest import load_keypair
        from longtail.solana_rpc import b58encode as _b58

        seed = bytes.fromhex(
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60"
        )
        pk = ed25519_publickey(seed)
        with tempfile.TemporaryDirectory() as td:
            cli = f"{td}/cli.json"
            with open(cli, "w") as fh:
                _json.dump(list(seed + pk), fh)
            s, p = load_keypair(cli)
            self.assertEqual((s, p), (seed, pk))
            b58f = f"{td}/b58.json"
            with open(b58f, "w") as fh:
                _json.dump({"public": _b58(pk), "secret_b58": _b58(seed + pk)}, fh)
            s, p = load_keypair(b58f)
            self.assertEqual((s, p), (seed, pk))


class TestReport(unittest.TestCase):
    def test_render_and_hash(self):
        report = {
            "generated_at": "2026-12-06T00:00:00Z",
            "data_mode_label": "DEMO",
            "token": {"name": "Test", "symbol": "TST", "mint": USDC_MINT,
                      "coingecko_id": "test", "price_usd": 1.0,
                      "market_cap_usd": 1_000_000, "fdv_usd": 1_000_000,
                      "volume_24h_usd": 10_000, "price_change_24h_pct": 1.5,
                      "categories": ["Test"], "market_cap_rank": 100,
                      "token_program": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA",
                      "is_token_2022": False},
            "pools": {"top_pool": {"name": "TST/SOL", "reserve_in_usd": 500_000,
                                   "pool_created_at": "2025-01-01T00:00:00Z"}},
            "signals": [sig.sig_mint_authority({"mint_authority": None}, False, ["E1"]).to_dict()],
            "scoring": {"risk_score": 0.0, "band": "LOW RISK", "band_note": "ok",
                        "coverage_pct": 15.0},
            "comparables": {},
            "evidence": [{"id": "E1", "source": "solana-rpc", "endpoint": "rpc getAccountInfo",
                          "fetched_at": "2026-12-06T00:00:00Z", "http_status": 200,
                          "ok": True, "note": ""}],
            "attribution": "attr",
            "disclaimer": "disc",
        }
        md = render_markdown(report)
        self.assertIn("Due-Diligence Memo", md)
        self.assertIn("[E1]", md)
        digest = report_hash(report)
        self.assertEqual(len(digest), 64)
        self.assertEqual(digest, report_hash(dict(report)))


if __name__ == "__main__":
    unittest.main()
