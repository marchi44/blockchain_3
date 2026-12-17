"""2 programa: įvestys, išvestys, mokestis ir SegWit/legacy dydžiai.

Naudojimas: python rpc_transaction.py [txid blockhash]
Be argumentų analizuojamas 1 BTC mokėjimas (evidence/txid.txt, evidence/labblock.txt) ir,
jei yra evidence/legacy_txid.txt, legacy transakcija palyginimui.
"""
import sys

from rpc_common import EVIDENCE, btc, connect, load_json, load_text, run, sats, sha256d  # pirmas: Windows OpenSSL pataisa

from bitcoin.core import CTransaction
from bitcoin.rpc import JSONRPCError


def size_check(raw_hex):
    """Pats suskaičiuoja base/total dydį, weight, vsize, txid ir wtxid iš raw baitų."""
    raw = bytes.fromhex(raw_hex)
    tx = CTransaction.deserialize(raw)
    base = tx.serialize({"include_witness": False})  # be marker/flag ir witness
    weight = 3 * len(base) + len(raw)
    return {
        "base_size": len(base),
        "total_size": len(raw),
        "weight": weight,
        "vsize": (weight + 3) // 4,  # ceil(weight / 4)
        "txid": sha256d(base)[::-1].hex(),
        "wtxid": sha256d(raw)[::-1].hex(),
    }


def compute_fee(input_values, outputs):
    """Mokestis = ankstesnių išleidžiamų išvesčių suma - naujų išvesčių suma (satoshi)."""
    return sum(input_values) - sum(sats(o["value"]) for o in outputs)


def prevout_value(rpc, wallets, prevouts, txid, n):
    """Grąžina (satoshi, šaltinis) išleidžiamai išvesčiai (txid, n) arba (None, priežastis)."""
    if (txid, n) in prevouts:  # susiejama pagal abu laukus, ne vien txid
        return sats(prevouts[(txid, n)]), "prevouts.json (listunspent prieš mokėjimą)"
    for name, w in wallets.items():
        try:
            prev_hex = w.gettransaction(txid)["hex"]
        except JSONRPCError:
            continue  # ne šios piniginės transakcija arba piniginė neįkelta
        return sats(rpc.decoderawtransaction(prev_hex)["vout"][n]["value"]), \
            f"ankstesnė tx: {name} gettransaction -> decoderawtransaction vout[{n}]"
    try:
        prev = rpc.getrawtransaction(txid, 1)  # pavyksta tik mempool arba su -txindex
        return sats(prev["vout"][n]["value"]), "getrawtransaction (mempool / txindex)"
    except JSONRPCError as e:
        return None, f"nerasta: ne prevouts.json, ne piniginės tx, be txindex ({e.error['message']})"


def owner(wallets, address):
    for name, w in wallets.items():
        try:
            info = w.getaddressinfo(address)
        except JSONRPCError:
            continue
        if info.get("ismine"):
            return f"{name} piniginė, etiketė {info.get('labels') or '-'}"
    return "nepriklauso MIF/student"


def analyze(rpc, wallets, prevouts, txid, blockhash):
    tx = rpc.getrawtransaction(txid, 1, blockhash)  # be txindex reikia bloko maišos
    print(f"\n=== transakcija {txid} ===")
    print(f"blokas {tx.get('blockhash', '(mempool)')}, patvirtinimų {tx.get('confirmations', 0)}")
    print(f"txid  {tx['txid']}\nhash  {tx['hash']}  (wtxid)")
    print(f"version {tx['version']}, locktime {tx['locktime']}, "
          f"size {tx['size']}, vsize {tx['vsize']}, weight {tx['weight']}")

    print("\nĮvestys (vin): suma įvestyje nesaugoma, (txid, vout) rodo į ankstesnę išvestį")
    input_values, coinbase, has_witness = [], False, False
    for i, vin in enumerate(tx["vin"]):
        has_witness |= bool(vin.get("txinwitness"))
        if "coinbase" in vin:
            coinbase = True
            print(f"  [{i}] coinbase {vin['coinbase']}: įprastų įvesčių nėra, mokesčio formulė netaikoma")
            continue
        witness = vin.get("txinwitness", [])
        value, source = prevout_value(rpc, wallets, prevouts, vin["txid"], vin["vout"])
        input_values.append(value)
        print(f"  [{i}] {vin['txid']}:{vin['vout']}  sequence {vin['sequence']}")
        print(f"       scriptSig: '{vin['scriptSig']['hex']}'  txinwitness: {len(witness)} elem. {witness}")
        print(f"       vertė: {'?' if value is None else f'{value} sat ({btc(value)} BTC)'}  <- {source}")

    print("\nIšvestys (vout): gavėjas nustatomas pagal adresą, ne pagal n")
    for out in tx["vout"]:
        spk = out["scriptPubKey"]
        address = spk.get("address")  # ne visi skriptai turi adresą (pvz. nulldata/OP_RETURN)
        who = owner(wallets, address) if address else "-"
        print(f"  [{out['n']}] {out['value']} BTC = {sats(out['value'])} sat, tipas {spk['type']}, "
              f"adresas {address or '(nėra address lauko)'}  -> {who}")

    fee = None
    if coinbase:
        print("\nMokestis: coinbase transakcijai neskaičiuojamas")
    elif None in input_values:
        print("\nMokestis: neapskaičiuotas, nes trūksta bent vienos ankstesnės išvesties vertės (žr. aukščiau)")
    else:
        fee = compute_fee(input_values, tx["vout"])
        print(f"\nMokestis: {sum(input_values)} - {sum(sats(o['value']) for o in tx['vout'])} = {fee} sat "
              f"({btc(fee)} BTC); tarifas {fee}/{tx['vsize']} vB = {fee / tx['vsize']:.2f} sat/vB")
        for name, w in wallets.items():
            try:
                wallet_fee = w.gettransaction(txid).get("fee")
            except JSONRPCError:
                continue
            if wallet_fee is not None:  # laukas yra tik siuntėjo piniginėje, ir jis neigiamas
                ok = abs(sats(wallet_fee)) == fee
                print(f"  patikra su {name} gettransaction.fee = {wallet_fee}: {'SUTAMPA' if ok else 'NESUTAMPA'}")

    sc = size_check(tx["hex"])
    print(f"\nDydžiai: base_size {sc['base_size']} (be witness), total_size {sc['total_size']}")
    print(f"  weight = 3*{sc['base_size']} + {sc['total_size']} = {sc['weight']} (RPC {tx['weight']})")
    print(f"  vsize = ceil({sc['weight']}/4) = {sc['vsize']} (RPC {tx['vsize']})")
    print(f"  txid = SHA256d(be witness) {'SUTAMPA' if sc['txid'] == tx['txid'] else 'NESUTAMPA'}, "
          f"wtxid = SHA256d(su witness) {'SUTAMPA' if sc['wtxid'] == tx['hash'] else 'NESUTAMPA'}")
    print(f"  įvestys turi witness: {has_witness}")
    assert (sc["weight"], sc["vsize"], sc["txid"], sc["wtxid"]) == \
        (tx["weight"], tx["vsize"], tx["txid"], tx["hash"]), "savarankiškas skaičiavimas nesutampa su RPC"

    return {"txid": tx["txid"], "hash": tx["hash"], "size": tx["size"], "vsize": tx["vsize"],
            "weight": tx["weight"], "base_size": sc["base_size"], "witness": has_witness,
            "scriptSig": tx["vin"][0].get("scriptSig", {}).get("hex", ""), "fee": fee}  # coinbase neturi scriptSig


def main():
    rpc = connect()
    wallets = {name: connect(name) for name in ("MIF", "student")}
    prevouts = {(u["txid"], u["vout"]): u["amount"] for u in load_json("prevouts.json")}

    if len(sys.argv) == 3:
        analyze(rpc, wallets, prevouts, sys.argv[1], sys.argv[2])
        return

    rows = [("SegWit mokėjimas", analyze(rpc, wallets, prevouts, load_text("txid.txt"), load_text("labblock.txt")))]
    if (EVIDENCE / "legacy_txid.txt").exists():
        rows.append(("legacy (P2PKH)", analyze(rpc, wallets, prevouts,
                                               load_text("legacy_txid.txt"), load_text("legacy_block.txt"))))

    print("\n=== Legacy ir SegWit palyginimas ===")
    for key in ("txid", "hash", "size", "base_size", "vsize", "weight", "witness", "scriptSig", "fee"):
        print(f"{key:10}" + "".join(f"  {label}: {str(r[key])[:20]:20}" for label, r in rows))


if __name__ == "__main__":
    run(main)
