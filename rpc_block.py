"""3 programa: bloko išvesčių suvestinė ir savarankiškai atkurta 80 baitų antraštė.

Naudojimas: python rpc_block.py [blockhash]   (numatytasis: evidence/labblock.txt)
"""
import struct
import sys

from rpc_common import btc, connect, hex_to_internal, load_text, run, sats, sha256d


def serialize_header(h):
    """80 baitų antraštė iš getblockheader(hash, true) / getblock laukų."""
    prev = h.get("previousblockhash", "00" * 32)  # genesis neturi ankstesnio bloko
    return (struct.pack("<I", h["version"] & 0xFFFFFFFF)  # 32 bitų laukas, little-endian
            + hex_to_internal(prev)
            + hex_to_internal(h["merkleroot"])
            + struct.pack("<III", h["time"], int(h["bits"], 16), h["nonce"]))


def block_hash(header: bytes) -> str:
    return sha256d(header)[::-1].hex()


def main():
    rpc = connect()
    blockhash = sys.argv[1] if len(sys.argv) > 1 else load_text("labblock.txt")
    blk = rpc.getblock(blockhash, 2)  # 2 = su dekoduotomis transakcijomis, atskiro getrawtransaction nereikia

    print(f"blokas {blk['hash']}, aukštis {blk['height']}, transakcijų {blk['nTx']}, "
          f"size {blk['size']}, weight {blk['weight']} / 4000000 WU")
    total = 0
    for i, tx in enumerate(blk["tx"]):
        tx_sum = sum(sats(o["value"]) for o in tx["vout"])
        total += tx_sum
        kind = "coinbase" if "coinbase" in tx["vin"][0] else "įprasta"
        print(f"  [{i}] {tx['txid']} ({kind}): {len(tx['vout'])} išv., {tx_sum} sat = {btc(tx_sum)} BTC")
    print(f"Visų išvesčių suma: {total} sat = {btc(total)} BTC")
    print("  Ši suma apima coinbase ir grąžą, todėl tai nėra naujų monetų ar ekonominių mokėjimų apimtis.")

    coinbase_out = sum(sats(o["value"]) for o in blk["tx"][0]["vout"])
    subsidy = (50 * 100_000_000) >> (blk["height"] // 150)  # regtest: halving kas 150 blokų
    print(f"  coinbase {coinbase_out} sat = subsidija {subsidy} + bloko mokesčiai {coinbase_out - subsidy} sat")

    print("\n=== Antraštės atkūrimas ===")
    fields = rpc.getblockheader(blockhash, True)
    header = serialize_header(fields)
    rpc_raw = rpc.getblockheader(blockhash, False)
    print(f"mano 80 baitų: {header.hex()}")
    print(f"RPC raw:       {rpc_raw}")
    print(f"baitai {'SUTAMPA' if header.hex() == rpc_raw else 'NESUTAMPA'} (ilgis {len(header)})")
    mine = block_hash(header)
    print(f"SHA256d apverstas: {mine}\nRPC hash:          {fields['hash']}  "
          f"-> {'SUTAMPA' if mine == fields['hash'] else 'NESUTAMPA'}")
    changed = block_hash(serialize_header({**fields, "nonce": (fields["nonce"] + 1) & 0xFFFFFFFF}))
    print(f"nonce+1 -> {changed}  (pasikeitė: {changed != mine})")

    bits = int(fields["bits"], 16)
    target = (bits & 0xFFFFFF) << (8 * ((bits >> 24) - 3))
    print(f"PoW: hash <= target ({fields['bits']} -> {target:064x}): {int(mine, 16) <= target}")
    print("Tai hash atkūrimo patikra, ne viso bloko galiojimo įrodymas.")
    assert header.hex() == rpc_raw and mine == fields["hash"] and changed != mine


if __name__ == "__main__":
    run(main)
