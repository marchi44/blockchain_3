"""Offline testai be mazgo: python -m unittest test_offline -v"""
import unittest
from decimal import Decimal

from rpc_block import block_hash, serialize_header
from rpc_common import hex_to_internal, load_json, load_text, sats
from rpc_transaction import compute_fee, size_check

# mainnet blokas 100000 (getblockheader laukai, paskaitos vektorius)
BLOCK_100000 = {
    "hash": "000000000003ba27aa200b1cecaad478d2b00432346c3f1f3986da1afd33e506",
    "version": 1,
    "previousblockhash": "000000000002d01c1fccc21636b607dfd930d31d01c3a62104612a1719011250",
    "merkleroot": "f3e94742aca4b5ef85488dc37c06c3282295ffec960994b2c0d5ac2a25a95766",
    "time": 1293623863,
    "bits": "1b04864c",
    "nonce": 274148111,
}


class HeaderTest(unittest.TestCase):
    def test_block_100000(self):
        header = serialize_header(BLOCK_100000)
        self.assertEqual(len(header), 80)
        self.assertEqual(block_hash(header), BLOCK_100000["hash"])

    def test_nonce_changes_hash(self):
        changed = serialize_header({**BLOCK_100000, "nonce": BLOCK_100000["nonce"] + 1})
        self.assertNotEqual(block_hash(changed), BLOCK_100000["hash"])

    def test_bad_hash_length_rejected(self):
        with self.assertRaises(ValueError):
            hex_to_internal("abcd")


class TransactionTest(unittest.TestCase):
    def test_segwit_payment_sizes(self):
        decoded = load_json("14_decoded.json")
        sc = size_check(load_text("13_raw.hex"))
        self.assertEqual(sc["weight"], 3 * sc["base_size"] + sc["total_size"])
        self.assertEqual((sc["total_size"], sc["weight"], sc["vsize"]),
                         (decoded["size"], decoded["weight"], decoded["vsize"]))
        self.assertEqual((sc["txid"], sc["wtxid"]), (decoded["txid"], decoded["hash"]))
        self.assertNotEqual(sc["txid"], sc["wtxid"])

    def test_legacy_sizes(self):
        sc = size_check(load_text("legacy_raw.hex"))
        self.assertEqual(sc["base_size"], sc["total_size"])
        self.assertEqual(sc["weight"], 4 * sc["total_size"])
        self.assertEqual(sc["txid"], sc["wtxid"])

    def test_fee_matches_wallet(self):
        # įvestis 250824f5...:0 - 50 BTC coinbase atlygis (rpc_transaction.py išvestis)
        outputs = load_json("14_decoded.json")["vout"]
        fee = compute_fee([sats(Decimal("50"))], outputs)
        self.assertEqual(fee, abs(sats(load_json("12_mif_tx.json")["fee"])))
        self.assertEqual(fee, 282)

    def test_sats_rejects_float_and_extra_precision(self):
        with self.assertRaises(TypeError):
            sats(0.1)
        with self.assertRaises(ValueError):
            sats(Decimal("0.000000001"))


if __name__ == "__main__":
    unittest.main()
