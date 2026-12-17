"""1 programa: prisijungimas prie regtest mazgo ir jo būsena."""
from datetime import datetime, timezone

from rpc_common import LAB_DIR, connect, run


def main():
    rpc = connect()
    observed = datetime.now(timezone.utc)
    info = rpc.getblockchaininfo()
    net = rpc.getnetworkinfo()
    best = rpc.getblockheader(info["bestblockhash"])
    tip_time = datetime.fromtimestamp(best["time"], timezone.utc)

    print(f"stebėjimo laikas:       {observed:%Y-%m-%d %H:%M:%S} UTC")
    print(f"datadir:                {LAB_DIR}")
    print(f"chain:                  {info['chain']}")
    print(f"blocks:                 {info['blocks']}")
    print(f"headers:                {info['headers']}")
    print(f"initialblockdownload:   {info['initialblockdownload']}")
    print(f"bestblockhash:          {info['bestblockhash']}")
    print(f"paskutinio bloko laikas: {tip_time:%Y-%m-%d %H:%M:%S} UTC "
          f"(senumas {int((observed - tip_time).total_seconds())} s)")
    print(f"programos versija:      {net['version']} {net['subversion']}")
    print(f"ryšiai (connections):   {net['connections']}, networkactive={net['networkactive']}")

    if info["chain"] != "regtest":
        raise SystemExit(f"KLAIDA: tikėtasi regtest, mazgas veikia {info['chain']} tinkle")
    if net["connections"] == 0:
        print("\n0 ryšių: izoliuotas regtest mazgas nežino kitų mazgų, todėl tai ne gedimas. "
              "Blokai atsiranda tik po generatetoaddress, todėl paskutinis blokas gali būti senas.")


if __name__ == "__main__":
    run(main)
