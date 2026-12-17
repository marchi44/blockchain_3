"""Bendri pagalbiniai dalykai 3 dalies programoms: RPC prisijungimas, klaidos, satoshi, SHA256d."""
import ctypes.util
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path

if sys.platform == "win32" and not ctypes.util.find_library("ssl"):
    # python-bitcoinlib 0.12.2 importuodama krauna OpenSSL per ctypes (raktams, kurių čia nenaudojame),
    # o Windows find_library("ssl") nieko neranda; nukreipiame į OpenSSL 3 libcrypto DLL iš PATH.
    _find = ctypes.util.find_library
    ctypes.util.find_library = lambda name: _find(name) or (_find("libcrypto-3-x64") if name == "libeay32" else None)

import bitcoin
from bitcoin.rpc import JSONRPCError, RawProxy

bitcoin.SelectParams("regtest")  # tik bibliotekos parametrai ir prievadas 18443; mazgo nepaleidžia

LAB_DIR = Path.home() / "bitcoin-regtest-mif"
CONF = LAB_DIR / "bitcoin.conf"  # gali neegzistuoti: tada biblioteka cookie ieško LAB_DIR/regtest/.cookie
EVIDENCE = Path(__file__).resolve().parent / "evidence"
COIN = 100_000_000


def connect(wallet=None, timeout=30):
    """RawProxy į vietinį regtest mazgą; su wallet - į /wallet/<vardas> endpoint."""
    if wallet is None:
        return RawProxy(btc_conf_file=str(CONF), timeout=timeout)
    # RawProxy /wallet/<vardas> kelią priima tik per service_url, todėl cookie dedamas į URL
    cookie = (LAB_DIR / "regtest" / ".cookie").read_text().strip()
    url = f"http://{cookie}@localhost:{bitcoin.params.RPC_PORT}/wallet/{wallet}"
    return RawProxy(service_url=url, timeout=timeout)


def sats(btc):
    """BTC (Decimal) -> sveiki satoshi. float atmetamas, kad nebūtų apvalinimo klaidų."""
    if isinstance(btc, float):
        raise TypeError("BTC sumos turi būti Decimal, ne float")
    value = Decimal(btc) * COIN
    if value != value.to_integral_value():
        raise ValueError(f"suma {btc} turi daugiau nei 8 skaitmenis po kablelio")
    return int(value)


def btc(sat):
    return f"{Decimal(sat) / COIN:.8f}"


def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def hex_to_internal(h: str) -> bytes:
    """RPC rodoma maiša (hex) -> 32 vidiniai baitai (apversta tvarka)."""
    raw = bytes.fromhex(h)
    if len(raw) != 32:
        raise ValueError(f"maiša turi būti 32 baitai, gauta {len(raw)}: {h!r}")
    return raw[::-1]


def load_json(name):
    # PowerShell Out-File -Encoding utf8 rašo BOM, todėl utf-8-sig
    return json.loads((EVIDENCE / name).read_text(encoding="utf-8-sig"), parse_float=Decimal)


def load_text(name):
    return (EVIDENCE / name).read_text(encoding="utf-8-sig").strip()


def run(main):
    """Paleidžia main() ir klaidas paverčia aiškiu pranešimu vietoje traceback."""
    try:
        main()
    except (ConnectionError, TimeoutError) as e:
        sys.exit(f"KLAIDA: nėra ryšio su mazgu localhost:{bitcoin.params.RPC_PORT} ({e}). "
                 f"Ar paleistas bitcoind -regtest -datadir={LAB_DIR}?")
    except JSONRPCError as e:
        sys.exit(f"KLAIDA: mazgas atmetė RPC užklausą (kodas {e.error['code']}): {e.error['message']}")
    except FileNotFoundError as e:
        sys.exit(f"KLAIDA: trūksta failo {e.filename}. Ar mazgas paleistas su šiuo datadir, ar įrodymai išsaugoti?")
    except ValueError as e:
        # RawProxy meta ValueError, kai nėra .cookie ir rpcpassword
        sys.exit(f"KLAIDA: {e}")
