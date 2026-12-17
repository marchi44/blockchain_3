# 3-oji papildoma užduotis: Bitcoin duomenų analizė

Visi čia cituojami RPC atsakymai išsaugoti kataloge [`evidence/`](evidence/). README pateikia jų ištraukas ir paaiškinimus.

---

## 1. Aplinka

| Komponentas | Reikšmė |
|---|---|
| OS | Windows 11 |
| Terminalas | Windows PowerShell |
| Bitcoin Core | **v31.0.0**, oficialus Windows leidimas (`bitcoin-31.0.0-win64-setup.exe`) |
| `bitcoind --version` | `Bitcoin Core daemon version v31.0.0` |
| `bitcoin-cli --version` | `Bitcoin Core RPC client version v31.0.0` |
| Tinklas | `regtest` (vietinė testavimo grandinė) |
| RPC prievadas | 18443 (numatytasis regtest), P2P 18444 |
| Duomenų katalogas | `%USERPROFILE%\bitcoin-regtest-mif` |

`getnetworkinfo` patvirtina tą pačią versiją: `"version": 310000`, `"subversion": "/Satoshi:31.0.0/"`. Mazgas (`bitcoind`) ir klientas (`bitcoin-cli`) yra to paties leidimo, todėl RPC komandų parametrai sutampa.

---

## 2. Mazgo paleidimas

Windows sistemoje `-daemon` nepalaikomas, todėl `bitcoind` paleidžiamas atskirame (sumažintame) lange per `Start-Process`. Bash funkciją `rcli` atitinka PowerShell funkcija:

```powershell
$bin     = "C:\Program Files\Bitcoin\daemon"
$lab_dir = "$env:USERPROFILE\bitcoin-regtest-mif"
New-Item -ItemType Directory -Force $lab_dir | Out-Null

Start-Process -FilePath "$bin\bitcoind.exe" -ArgumentList "-regtest","-datadir=$lab_dir" -WindowStyle Minimized

function rcli { & "$bin\bitcoin-cli.exe" -regtest "-datadir=$lab_dir" @args }
rcli -rpcwait getblockchaininfo
```

- `-regtest` paleidžia tikrą Bitcoin Core mazgą su privačia grandine, kurioje blokus galima kurti akimirksniu. Mainnet istorijos (>600 GB) siųstis nereikia.
- `-datadir` laiko visą laboratorijos būseną (grandinę, pinigines, `.cookie`) atskirame kataloge, nepriklausomai nuo pagrindinio Bitcoin katalogo.
- `rcli` kiekvienai komandai perduoda tą patį tinklą ir katalogą, todėl klientas tuo pačiu OS vartotoju perskaito mazgo `regtest\.cookie` ir prisijungia be atskiro slaptažodžio.
- `-rpcwait` laukia, kol mazgas bus pasiruošęs priimti RPC užklausas.

### 2.1 Paleidimo patikra

**`getblockchaininfo`** ([`evidence/01_blockchaininfo.json`](evidence/01_blockchaininfo.json)):

```json
{
  "chain": "regtest",
  "blocks": 0,
  "headers": 0,
  "bestblockhash": "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206",
  "bits": "207fffff",
  "difficulty": 4.656542373906925e-10,
  "time": 1296688602,
  "initialblockdownload": true,
  "pruned": false
}
```

| Laukas | Reikšmė | Paaiškinimas |
|---|---|---|
| `chain` | `regtest` | Aktyvus tinklas tikrinamas būtent čia, o ne pagal versiją ar prievadą. |
| `blocks`, `headers` | 0, 0 | Grandinėje tik **genesis blokas** (aukštis 0). Jis įrašytas Bitcoin Core kode, todėl visi regtest mazgai prasideda nuo to paties bloko. |
| `bestblockhash` | `0f9188f1…2206` | Standartinio regtest genesis bloko maiša. |
| `time` | 1296688602 | 2011-02-03, genesis bloko laiko žyma. Todėl grandinė atrodo „sena“. |
| `bits` / `difficulty` | `207fffff` / ≈0 | Lengviausias galimas sudėtingumas: bet koks procesorius bloką „iškasa“ akimirksniu. |
| `initialblockdownload` | `true` | Mazgas laiko save „besivejančiu“, nes naujausio bloko laikas labai senas. Tai ne gedimas: niekas nesisiunčia, nes kitų mazgų nėra. Pirmas naujas blokas su dabartine laiko žyma šią reikšmę pakeičia į `false`. |

**`getconnectioncount`** → `0`. **`getnetworkinfo`** ([`evidence/02_networkinfo.json`](evidence/02_networkinfo.json)): `"connections": 0`, `"connections_in": 0`, `"connections_out": 0`, `"networkactive": true`.

**Kodėl 0 ryšių ir senas blokas nereiškia gedimo?** Regtest mazgas paleistas izoliuotai: jis nežino jokių kitų mazgų adresų ir niekas jo neieško (kaip telefonas lėktuvo režimu). Tinklo funkcija įjungta (`networkactive: true`), tačiau nėra su kuo jungtis. Bloko senumas kyla iš genesis bloko laiko žymos ir išnyksta, kai sukuriamas pirmas blokas.

**Privatumas.** `getnetworkinfo` lauke `localaddresses` Bitcoin Core rodo maršrutizuojamus (viešai pasiekiamus) šio kompiuterio IP adresus. Prieš publikuojant jie pakeisti į `"paslepta del saugumo"`: darbo vertinimui jie nereikalingi, o viešas IP adresas atskleidžia vietą ir interneto tiekėją. Dėl tos pačios priežasties repozitorijoje nėra `.cookie` failo ir piniginių katalogų.

---

## 3. Piniginės ir subrendęs atlygis

```powershell
rcli -named createwallet wallet_name=MIF load_on_startup=true
rcli -named createwallet wallet_name=student load_on_startup=true

$miner     = rcli -rpcwallet=MIF     getnewaddress "mining"  "bech32"
$recipient = rcli -rpcwallet=student getnewaddress "payment" "bech32"

rcli generatetoaddress 101 $miner
rcli -rpcwallet=MIF getbalances
```

- **MIF** ir **student** yra vietiniai piniginių vardai, o **mining** ir **payment** – adresų etiketės. Jie egzistuoja tik piniginių failuose. Grandinėje saugomos tik išleidimo sąlygos (`scriptPubKey`), ne vardai. Monetos yra regtest BTC, ne nauja valiuta „MIF“.
- `bech32` sukuria **native SegWit v0** (P2WPKH) adresus. Regtest tinkle jie prasideda `bcrt1q…` (mainnet – `bc1q…`).
- `generatetoaddress 101 $miner` iškasa 101 bloką, o kiekvieno bloko coinbase atlygis atitenka MIF adresui.

**`getbalances` po 101 bloko** ([`evidence/05_balances.json`](evidence/05_balances.json)):

```json
{
  "mine": {
    "trusted": 50.00000000,
    "untrusted_pending": 0.00000000,
    "immature": 5000.00000000
  },
  "lastprocessedblock": {
    "hash": "33f93907fc74d643a13b623a90bed0eb03493e080ded04c2c5cc53533ec9f227",
    "height": 101
  }
}
```

**Kodėl būtent `trusted = 50` ir `immature = 5000`?** Bitcoin taiko **coinbase brandos taisyklę**: naujai iškastas monetas galima išleisti tik tada, kai ant jų bloko pastatyta dar 100 blokų (`COINBASE_MATURITY = 100`).

- Bloko **1** atlygis aukštyje 101 turi 100 patvirtinimų „virš savęs“, todėl jau išleidžiamas: **1 × 50 = 50 BTC** (`trusted`).
- Blokų **2–101** atlygiai dar nesubrendę: **100 × 50 = 5000 BTC** (`immature`).

Taisyklė egzistuoja, nes blokas gali tapti našlaičiu (orphan) per grandinės reorganizaciją, o tokio bloko coinbase monetos tiesiog išnyktų kartu su visomis iš jų išleistomis transakcijomis. 100 blokų laukimas tokią situaciją praktiškai pašalina. Regtest atlygis prasideda nuo 50 BTC ir mažėja perpus kas 150 blokų. Tai nėra mainnet atlygio grafikas.

> **Pastaba apie eigą.** Komanda `generatetoaddress 101` vykdyta du kartus: pirmą kartą (aukščiai 1–101, paskutinis blokas `33f93907…f227`) prieš `getbalances`, antrą kartą (aukščiai 102–202) prieš mokėjimą. Failas [`evidence/04_generate101.json`](evidence/04_generate101.json) saugo **antrojo** paleidimo blokų maišas (paskutinė – `71023a56…a380`, aukštis 202). Todėl mokėjimo metu grandinės aukštis buvo **202**, ne 101 (tai matyti `08_student_tx_before.json` lauke `lastprocessedblock.height`), o MIF turėjo daugiau subrendusių coinbase išvesčių. Grandinės teisingumui tai įtakos neturi, tačiau tai paaiškina žemiau aprašytą `prevouts.json` ir faktinės įvesties nesutapimą.

---

## 4. Mokėjimas: nuo mempool iki bloko

```powershell
rcli -rpcwallet=MIF listunspent | Out-File -Encoding utf8 evidence\prevouts.json

$txid = rcli -rpcwallet=MIF -named sendtoaddress "address=$recipient" amount=1 fee_rate=2

rcli getmempoolinfo                           # prieš patvirtinimą
rcli -rpcwallet=student gettransaction $txid  # prieš patvirtinimą

rcli generatetoaddress 1 $miner
$labblock = rcli getbestblockhash

rcli getmempoolinfo                           # po patvirtinimo
rcli -rpcwallet=student gettransaction $txid  # po patvirtinimo
rcli -rpcwallet=MIF gettransaction $txid      # siuntėjo pusė (mokestis)

$raw = rcli getrawtransaction $txid false $labblock
rcli decoderawtransaction $raw
```

- `-named` leidžia argumentus nurodyti pagal pavadinimą.
- `amount=1` yra **BTC**, o `fee_rate=2` yra **sat/vB**, ne mokestis BTC. Mokestis priklauso nuo transakcijos virtualaus dydžio.
- Numatytuoju atveju mokestis pridedamas siuntėjui, todėl gavėjas gauna lygiai 1 BTC.
- PowerShell sistemoje `>` (Windows PowerShell 5.1) rašo UTF-16, todėl įrodymai saugomi su `Out-File -Encoding utf8`, kad juos galėtų skaityti Python (3 dalis).

### 4.1 Pagrindiniai identifikatoriai

| | Reikšmė | Failas |
|---|---|---|
| `txid` | `31d6a064823592c347d15f17c3c5a9d823fb41cd83365d2641aa606ef7c0e4c4` | [`txid.txt`](evidence/txid.txt) |
| `wtxid` (`hash`) | `24a574462bf624a452947e8ea08556004dc5d6eb09a4f48968072ec76fbdbaba` | [`14_decoded.json`](evidence/14_decoded.json) |
| `labblock` | `37099648ec15e69d4e6df0b5055e25494cf32cc3cdea1db3635c4ba2aa0f1811` | [`labblock.txt`](evidence/labblock.txt) |
| Bloko aukštis | 203 | [`11_student_tx_after.json`](evidence/11_student_tx_after.json) |
| Išsiųsta | 2026-12-17 10:31:30 (UTC+2), `time = 1797496290` | |
| Patvirtinta | 2026-12-17 10:34:37 (UTC+2), `blocktime = 1797496477` | |

### 4.2 Būsenų palyginimas

| Rodiklis | Prieš bloką | Po bloko | Šaltinis |
|---|---|---|---|
| `getmempoolinfo.size` | **1** | **0** | `07_mempool_before.json` / `10_mempool_after.json` |
| `getmempoolinfo.bytes` | 141 | 0 | – " – |
| `getmempoolinfo.total_fee` | 0.00000282 | 0 | – " – |
| `getmempoolinfo.unbroadcastcount` | 1 | 0 | – " – |
| `gettransaction.confirmations` | **0** | **1** | `08_student_tx_before.json` / `11_student_tx_after.json` |
| `gettransaction.trusted` | `false` | (laukas nebepateikiamas) | – " – |
| `blockhash`, `blockheight` | nėra | `37099648…1811`, 203 | – " – |
| `blockindex` | nėra | 1 | – " – |
| `bip125-replaceable` | `yes` | `no` | – " – |

**Paaiškinimas.**

- **Priėmimas į mempool ir patvirtinimas yra du skirtingi įvykiai.** Po `sendtoaddress` mazgas patikrino transakciją (parašą, įvesties egzistavimą ir neišleidimą, mokestį) ir įdėjo ją į **mempool** – „laukiamąjį“. Transakcija tuo metu *priimta*, bet *nepatvirtinta*: 0 patvirtinimų, gavėjo piniginė jos nelaiko patikima (`trusted: false`).
- Po `generatetoaddress 1` transakcija įtraukta į bloką 203, todėl ji pašalinta iš mempool (`size` 1 → 0) ir gavo pirmą patvirtinimą (`confirmations` 0 → 1). Kiekvienas vėlesnis blokas pridės dar po vieną patvirtinimą.
- `blockindex: 1` reiškia, kad mokėjimas yra **antroji** bloko transakcija. Indeksu 0 visada eina bloko coinbase transakcija.
- `bytes: 141` mempool'e sutampa su transakcijos `vsize` (žr. 5 skyrių), o `total_fee: 0.00000282` – su sumokėtu mokesčiu.
- `unbroadcastcount: 1` prieš bloką rodo, kad mazgas transakcijos niekam neperdavė: jis neturi ryšių. Izoliuotame regtest tai tikėtina.
- `bip125-replaceable: yes` reiškė, kad nepatvirtintą transakciją buvo galima pakeisti kita su didesniu mokesčiu (Replace-By-Fee). Po patvirtinimo pakeisti nebegalima (`no`).

---

## 5. Transakcijos turinys

Iš bloko gauti neapdoroti baitai ([`13_raw.hex`](evidence/13_raw.hex), 444 hex simboliai = 222 baitai) dekoduoti su `decoderawtransaction` ([`14_decoded.json`](evidence/14_decoded.json)).

> `getrawtransaction $txid false $labblock` reikalauja bloko maišos, nes mazgas paleistas be `-txindex`. Be pilno transakcijų indekso patvirtintą transakciją mazgas randa tik tada, kai nurodomas ją turintis blokas. Todėl `labblock` išsaugotas iškart po generavimo.

### 5.1 Bendri laukai

| Laukas | Reikšmė | Paaiškinimas |
|---|---|---|
| `version` | 2 | Transakcijos versija (leidžia BIP 68 santykinius laiko užraktus). |
| `size` | 222 | Visas dydis baitais, įskaitant witness. |
| `weight` | 561 | Svoris (weight units). Bloko riba – 4 000 000 WU. |
| `vsize` | 141 | `ceil(561 / 4) = 141` virtualūs baitai. Pagal jį skaičiuojamas mokestis. |
| `locktime` | 202 | Lygus tuometiniam grandinės aukščiui (*anti-fee-sniping*): transakcija negali patekti į bloką, žemesnį nei 203. |

Patikra: `weight = 3 × base_size + total_size` → `561 = 3 × base_size + 222` → `base_size = 113` baitų be witness. SegWit įvesties parašai (witness) skaičiuojami su ketvirtadalio svoriu, todėl `vsize` (141) mažesnis nei `size` (222). Detali `base_size` patikra serializuojant atliekama 3 dalyje.

### 5.2 Įvestis (`vin`)

```json
{
  "txid": "250824f584df1607677a489927ad5cd4fe5a160fd7341205fda09f1002c2af88",
  "vout": 0,
  "scriptSig": { "asm": "", "hex": "" },
  "txinwitness": [
    "3044...b401",
    "03f67947cbcdb7a7b0a294b9fbf4e2ccaf5240c77062a65366097c0be412e8f320"
  ],
  "sequence": 4294967293
}
```

- **Įvestyje nėra sumos.** Pora `(txid, vout)` tik **nurodo**, kurią ankstesnę išvestį išleidžiame: ankstesnės transakcijos `250824f5…af88` išvestį Nr. 0. Kad sužinotume sumą, reikia perskaityti tą ankstesnę išvestį (3 dalies mokesčio skaičiavimas).
- `scriptSig` tuščias, o duomenys perkelti į `txinwitness`. Tai būdinga **P2WPKH** išleidimui: witness turi du elementus – ECDSA parašą (DER formatu, pabaigoje `01` = `SIGHASH_ALL`) ir 33 baitų suspaustą viešąjį raktą (`03…`). Mazgas patikrina, kad viešojo rakto HASH160 sutampa su išleidžiamos išvesties `scriptPubKey`, ir kad parašas galioja.
- Viešasis raktas `03f67947…f320` sutampa su raktu `prevouts.json` aprašyme (`desc`). Vadinasi, išleista išvestis priklauso tam pačiam MIF „mining“ adresui `bcrt1q0p85…3jg`, kuriam buvo kasami visi blokai.
- `sequence = 4294967293 = 0xFFFFFFFD` (< `0xFFFFFFFE`) signalizuoja RBF galimybę. Tai paaiškina `bip125-replaceable: yes` prieš patvirtinimą.

### 5.3 Išvestys (`vout`)

| `n` | Suma (BTC) | Satoshi | Adresas | Tipas | Paskirtis |
|---|---|---|---|---|---|
| 0 | 48.99999718 | 4 899 999 718 | `bcrt1qzujfvf2wspshq3vlkj79z6fq0kwdk2tu2psj8h` | `witness_v0_keyhash` | **Grąža** į MIF |
| 1 | 1.00000000 | 100 000 000 | `bcrt1q2kkyhjkyx9c5mv08npp4whj73gjsdfyal5dhm0` | `witness_v0_keyhash` | **Mokėjimas** student'ui |

- **Gavėjas neatpažįstamas pagal `n = 0`.** Šiame mokėjime gavėjas yra išvestis **Nr. 1**, o grąža – Nr. 0. Bitcoin Core išvesčių tvarką parenka atsitiktinai (privatumo sumetimais), todėl gavėją reikia nustatyti pagal adresą. Tai patvirtina ir student piniginė: `gettransaction.details[0].vout = 1`, `address = bcrt1q2kky…hm0`, `label = payment`.
- `scriptPubKey` forma `0 <20 baitų>` (`0014…`) = SegWit versija 0 + 20 baitų viešojo rakto HASH160. Tai P2WPKH išleidimo sąlyga: „išleisti gali tas, kas pateiks raktą su tokia maiša ir galiojantį parašą“.
- Abi naujos išvestys yra SegWit, bet tai pats savaime neįrodo, kad įvestis turi witness. Tai patvirtina tik `vin[0].txinwitness` buvimas (5.2 skyrius).

### 5.4 Mokesčio sąskaita

Išleista išvestis `250824f5…:0` yra coinbase atlygis (50 BTC). Sumos suderintos satoshi tikslumu:

```
įvestis:   5 000 000 000 sat  (50.00000000 BTC)
išvestys: −4 899 999 718 sat  (grąža)
          −  100 000 000 sat  (gavėjas)
          ─────────────────────
mokestis:            282 sat  (0.00000282 BTC)
```

- Siuntėjo piniginė patvirtina: `12_mif_tx.json` → `"fee": -0.00000282` (neigiamas, nes tai MIF išlaidos; lyginama absoliuti vertė).
- Faktinis tarifas: `282 sat / 141 vB = 2,0 sat/vB` – tiksliai tiek, kiek nurodyta `fee_rate=2`.

---

## 6. Išvados

1. **Mazgas veikia ir yra izoliuotas.** `chain = regtest`, versija v31.0.0, 0 ryšių. Tai tikėtina vieno proceso regtest aplinkoje, o ne gedimas: tinklas aktyvus, tik nėra kitų mazgų.
2. **Coinbase brandos taisyklė patvirtinta skaičiais:** po 101 bloko išleidžiami tik 50 BTC (vieno bloko atlygis), o 5000 BTC lieka nesubrendę.
3. **Priėmimas ir patvirtinimas yra atskiri etapai.** Mokėjimas pirmiausia buvo mempool'e (mempool `size = 1`, 0 patvirtinimų, `trusted: false`), o po vieno bloko – bloke 203 (mempool `size = 0`, 1 patvirtinimas).
4. **Mokestis apskaičiuotas ir sutampa su pinigine:** 282 sat = įvesčių suma − išvesčių suma; tarifas 2 sat/vB atitinka `fee_rate=2`.
5. **Transakcija yra SegWit (P2WPKH):** tuščias `scriptSig`, parašas ir viešasis raktas `txinwitness` lauke, `vsize` (141) < `size` (222).
6. **Išvesčių numeriai nefiksuoti:** gavėjas buvo `n = 1`, grąža `n = 0`. Analizė turi remtis adresais, ne pozicija.

### Ko ši dalis neįrodo

- Regtest su vienu mazgu nesimuliuoja tinklo: nėra transakcijų ar blokų platinimo kitiems mazgams, konkuruojančių kasėjų ir reorganizacijų.
- Sėkmingas `decoderawtransaction` tik parodo, kad baitai turi teisingą formatą. Galiojimą pagal grandinės būseną (parašai, neišleistos įvestys, brandos taisyklė) patikrino pats mazgas, priimdamas transakciją į mempool ir bloką.
- Monetos ir sumos yra regtest BTC. Jos neturi vertės, o atlygio grafikas skiriasi nuo mainnet.

---

## 7. Įrodymų failai

| Failas | Komanda | Būsena |
|---|---|---|
| `01_blockchaininfo.json` | `getblockchaininfo` | po paleidimo, aukštis 0 |
| `02_networkinfo.json` | `getnetworkinfo` | `localaddresses` paslėpti |
| `04_generate101.json` | `generatetoaddress 101` | antrasis paleidimas, aukščiai 102–202 |
| `05_balances.json` | `-rpcwallet=MIF getbalances` | aukštis 101 |
| `prevouts.json` | `-rpcwallet=MIF listunspent` | aukštis 101 (žr. 5.4 pastabą) |
| `txid.txt` | `sendtoaddress` | mokėjimo txid |
| `07_mempool_before.json` | `getmempoolinfo` | prieš bloką |
| `08_student_tx_before.json` | `-rpcwallet=student gettransaction` | prieš bloką |
| `09_generate1.json` | `generatetoaddress 1` | patvirtinantis blokas |
| `labblock.txt` | `getbestblockhash` | blokas 203 |
| `10_mempool_after.json` | `getmempoolinfo` | po bloko |
| `11_student_tx_after.json` | `-rpcwallet=student gettransaction` | po bloko |
| `12_mif_tx.json` | `-rpcwallet=MIF gettransaction` | siuntėjo pusė, `fee` |
| `13_raw.hex` | `getrawtransaction txid false labblock` | neapdoroti baitai |
| `14_decoded.json` | `decoderawtransaction` | dekoduota transakcija |
| `legacy_txid.txt`, `legacy_block.txt`, `legacy_raw.hex` | `send` iš P2PKH įvesties, `getrawtransaction` | legacy pavyzdys, blokas 206 |
| `20_rpc_example.txt` | `rpc_example.py` | aukštis 206 |
| `21_rpc_transaction.txt` | `rpc_transaction.py` | mokėjimas + legacy |
| `22_rpc_block.txt` | `rpc_block.py` | blokas 203 |
| `23_rpc_coinbase.txt` | `rpc_transaction.py <coinbase txid> <labblock>` | coinbase, išvestis be adreso |
| `24_tests.txt` | `python -m unittest test_offline` | 7 testai OK |

---

## 8. Bitcoin duomenų analizė su Python (3 dalis)

Visos trys programos vykdytos **regtest** tinkle prieš tą patį vietinį mazgą, naudojant 4 skyriaus mokėjimą ir jį patvirtinusį bloką 203. Programų išvestys išsaugotos `evidence/20_…`–`24_…` failuose. Stebėjimo laikas: **2026-12-17 09:16 UTC**.

### 8.1 Aplinka ir paleidimas

| Komponentas | Reikšmė |
|---|---|
| Python | 3.12.11 (MSYS2 UCRT64, `C:\msys64\ucrt64\bin\python.exe`) |
| Biblioteka | `python-bitcoinlib==0.12.2` ([`requirements.txt`](requirements.txt)) |
| RPC klientas | `bitcoin.rpc.RawProxy`, `localhost:18443`, autentifikacija per `regtest\.cookie` |
| Mazgas | Bitcoin Core v31.0.0, `%USERPROFILE%\bitcoin-regtest-mif` |

```powershell
C:\msys64\ucrt64\bin\python.exe -m venv .venv
.venv\bin\python.exe -m pip install python-bitcoinlib==0.12.2
.venv\bin\python.exe -m pip freeze > requirements.txt

.venv\bin\python.exe rpc_example.py
.venv\bin\python.exe rpc_transaction.py              # mokėjimas + legacy palyginimas
.venv\bin\python.exe rpc_transaction.py <txid> <blockhash>
.venv\bin\python.exe rpc_block.py [blockhash]        # numatytasis: labblock
.venv\bin\python.exe -m unittest test_offline -v     # offline testai be mazgo
```

| Failas | Paskirtis |
|---|---|
| [`rpc_common.py`](rpc_common.py) | Prisijungimas (`RawProxy`, piniginių `/wallet/<vardas>` endpoint), satoshi konvertavimas, SHA256d, klaidų pranešimai |
| [`rpc_example.py`](rpc_example.py) | Mazgo būsena |
| [`rpc_transaction.py`](rpc_transaction.py) | Įvestys, išvestys, mokestis, legacy / SegWit dydžiai |
| [`rpc_block.py`](rpc_block.py) | Bloko išvesčių suvestinė, antraštės ir hash atkūrimas |
| [`test_offline.py`](test_offline.py) | 7 testai be mazgo (mainnet blokas 100000, išsaugoti raw baitai, mokestis, klaidingi duomenys) |

**Prisijungimo pastabos.**
- `SelectParams("regtest")` tik parenka bibliotekos parametrus ir prievadą 18443, mazgo nepaleidžia. `bitcoin.conf` kataloge nėra, todėl biblioteka cookie ieško `bitcoin-regtest-mif\regtest\.cookie`. CLI ir Python pasiekia tą patį mazgą (abu rodo `bestblockhash 37099648…1811` po mokėjimo).
- Piniginių užklausoms (`gettransaction`, `getaddressinfo`) kai įkeltos dvi piniginės, reikia URL kelio `/wallet/MIF` arba `/wallet/student`. `RawProxy` jį priima tik per `service_url`, todėl cookie įdedamas į URL lokaliai ir niekur nesaugomas.
- **Windows pataisa.** `python-bitcoinlib 0.12.2` importuojama per `ctypes` krauna OpenSSL (raktų funkcijoms, kurių čia nenaudojame), o Windows `find_library("ssl")` nieko neranda ir importas lūžta. `rpc_common.py` nukreipia paiešką į `libcrypto-3-x64.dll`, kuri turi būti `PATH` kataloge.
- **Sumos** skaičiuojamos sveikais satoshi: `RawProxy` JSON trupmenas grąžina kaip `Decimal`, o `sats()` atmeta `float` ir daugiau nei 8 skaitmenis po kablelio.
- **Klaidos** paverčiamos aiškiu pranešimu: neveikiantis mazgas (`KLAIDA: nėra ryšio su mazgu localhost:18443 … Ar paleistas bitcoind …?`), RPC klaida (`KLAIDA: mazgas atmetė RPC užklausą (kodas -8): parameter 1 must be of length 64`), trūkstamas failas ar cookie.

### 8.2 `rpc_example.py`: mazgo būsena ([`20_rpc_example.txt`](evidence/20_rpc_example.txt))

| Laukas | Reikšmė | Paaiškinimas |
|---|---|---|
| `chain` | `regtest` | Aktyvus tinklas tikrinamas `getblockchaininfo.chain`; programa sustoja, jei tinklas kitas. |
| `blocks` / `headers` | 206 / 206 | Visos žinomos antraštės turi ir patikrintus blokus. 204–206 sukurti legacy pavyzdžiui (8.4). |
| `initialblockdownload` | `false` | Paskutinio bloko laikas naujas, todėl mazgas nebelaiko savęs „besivejančiu“ (po paleidimo buvo `true`, žr. 2.1). |
| `getnetworkinfo.version` | 310000, `/Satoshi:31.0.0/` | Tai **programos** versija, ne tinklas. |
| `connections` | 0, `networkactive=True` | |
| paskutinio bloko senumas | 219 s | |

**Kodėl 0 ryšių ir senas blokas nereiškia gedimo?** Izoliuotas regtest mazgas nežino kitų mazgų adresų, todėl tinklas įjungtas, bet nėra su kuo jungtis. Nauji blokai atsiranda tik po `generatetoaddress`, todėl tarp komandų paskutinis blokas „sensta“ – tai ne sinchronizacijos sutrikimas.

### 8.3 `rpc_transaction.py`: 1 BTC mokėjimo analizė ([`21_rpc_transaction.txt`](evidence/21_rpc_transaction.txt))

Transakcija gauta su `getrawtransaction(txid, 1, labblock)`. Bloko maiša būtina, nes mazgas be `-txindex`.

| Laukas | Reikšmė |
|---|---|
| `txid` | `31d6a064823592c347d15f17c3c5a9d823fb41cd83365d2641aa606ef7c0e4c4` |
| `hash` (wtxid) | `24a574462bf624a452947e8ea08556004dc5d6eb09a4f48968072ec76fbdbaba` |
| `version` / `locktime` | 2 / 202 |
| `size` / `vsize` / `weight` | 222 / 141 / 561 |

**Įvestis.** `vin[0]` = `250824f5…af88:0`, `scriptSig` tuščias, `txinwitness` 2 elementai (DER parašas su `01` = `SIGHASH_ALL` ir 33 baitų suspaustas viešasis raktas). Įvestyje sumos nėra – pora `(txid, vout)` tik nurodo ankstesnę išvestį.

**Išvestys.**

| `n` | Satoshi | Tipas | Adresas | Kam priklauso (`getaddressinfo.ismine`) |
|---|---|---|---|---|
| 0 | 4 899 999 718 | `witness_v0_keyhash` | `bcrt1qzujf…sj8h` | MIF – **grąža** |
| 1 | 100 000 000 | `witness_v0_keyhash` | `bcrt1q2kky…hm0` | student, etiketė `payment` – **gavėjas** |

Gavėjas nustatomas pagal adresą ir piniginę, ne pagal `n`: šiame mokėjime gavėjas yra `n = 1`. Programa nelūžta, kai išvestis neturi `address` lauko: coinbase transakcijos išvestis `[1]` (`nulldata`, 0 sat, SegWit witness commitment) išvedama kaip „nėra address lauko“ ([`23_rpc_coinbase.txt`](evidence/23_rpc_coinbase.txt)).

#### A. Mokestis

Mokestis = ankstesnių išleidžiamų išvesčių suma − naujų išvesčių suma. Įvesties vertė ieškoma tokia tvarka, ir programa išveda, kuris šaltinis panaudotas:

1. `prevouts.json` pagal **abu** laukus `(txid, vout)`;
2. ankstesnė transakcija per piniginės `gettransaction` → `decoderawtransaction` → `vout[n]`;
3. `getrawtransaction(txid, 1)` (veikia tik mempool arba su `txindex`); jei ir čia nėra – mokestis neskaičiuojamas, nurodoma priežastis.

`prevouts.json` išsaugotas aukštyje 101 ir turi tik `e5a1f3f8…80b5:0`, o mokėjimas išleido `250824f5…af88:0` (žr. 3 skyriaus pastabą). Todėl ši įvestis rasta **2 būdu** – per MIF `gettransaction`:

```
įvestis  250824f5…:0          5 000 000 000 sat   (MIF gettransaction -> decoderawtransaction vout[0])
išvestys 4 899 999 718 + 100 000 000 = 4 999 999 718 sat
mokestis                                  282 sat = 0.00000282 BTC
tarifas  282 / 141 vB                    2.00 sat/vB
```

Patikra: MIF `gettransaction.fee = -0.00000282` → |−282| = 282 – **sutampa**. Tarifas lygus nurodytam `fee_rate=2`. Lyginama su `vsize`, ne su `size`: 282 / 222 = 1,27 būtų klaidingas „tarifas“, nes witness baitai sveria ketvirtadaliu. Coinbase transakcijai programa mokesčio neskaičiuoja (ji neturi įprastų įvesčių).

#### B. Legacy ir SegWit palyginimas

Paskaitos istorinio legacy pavyzdžio raw hex neturėjau, todėl tame pačiame regtest sukurta tikra legacy transakcija: student piniginė gavo 0,5 BTC į `legacy` (P2PKH) adresą (blokas 204), o tada ta išvestis išleista į P2PKH adresus (`send` su `inputs`, `add_inputs=false`, `change_type=legacy`, `fee_rate=2`). Transakcija patvirtinta bloke 206 `777ce8a3…a3cf` ([`legacy_txid.txt`](evidence/legacy_txid.txt), [`legacy_block.txt`](evidence/legacy_block.txt), [`legacy_raw.hex`](evidence/legacy_raw.hex)).

| Laukas | SegWit mokėjimas (P2WPKH) | Legacy (P2PKH) |
|---|---|---|
| `txid` | `31d6a064…e4c4` | `85b308fd…ab5d` |
| `hash` (wtxid) | `24a57446…baba` – **skiriasi** nuo txid | `85b308fd…ab5d` – **lygus** txid |
| `size` (total_size) | 222 | 225 |
| `base_size` (be witness) | 113 | 225 |
| `weight` = 3·base + total | 3·113 + 222 = **561** | 3·225 + 225 = **900** = 4·size |
| `vsize` = ceil(weight/4) | **141** | **225** = size |
| `scriptSig` | tuščias | `47 3044…9601 21 0294…dce7` (parašas + viešasis raktas) |
| `txinwitness` | 2 elementai | nėra |
| mokestis (2 sat/vB) | 282 sat | 450 sat |

- `base_size` gautas **pačių serializuojant** transakciją be witness (`CTransaction.serialize({"include_witness": False})`), o ne paimtas iš RPC. Iš jo apskaičiuoti `weight`, `vsize`, `txid = SHA256d(base)` ir `wtxid = SHA256d(visi baitai)` abiem transakcijoms **sutampa su RPC** (programa tai tikrina `assert`).
- Abiejų transakcijų baitų dydis beveik vienodas (222 ir 225), bet SegWit `vsize` 141 vs 225. Witness duomenys sveria 1 WU/baitą, kiti – 4 WU/baitą, todėl tuo pačiu 2 sat/vB tarifu SegWit mokėjimas kainavo 282 sat, legacy – 450 sat.
- Witness buvimas nustatomas iš **įvesčių** (`txinwitness`), ne iš išvesčių tipo: legacy transakcijos išvestys yra `pubkeyhash`, o SegWit – `witness_v0_keyhash`, bet tai, kaip bus *išleista* išvestis, apie šios transakcijos įvestis nieko nepasako.
- **Identifikatorius ir pasirašomas pranešimas.** `txid` skaičiuojamas iš serializacijos be witness. SegWit atveju parašas yra witness dalyje, todėl jo pakeitimas (pvz., kita, bet galiojanti parašo forma) nekeičia txid – tai pašalina transakcijų *malleability* problemą (BIP 141). `wtxid` apima ir witness, todėl skiriasi. Legacy atveju parašas yra `scriptSig`, kuris įeina į txid, todėl `txid == wtxid`. Parašas pasirašo ne txid, o atskirai suformuotą *sighash* pranešimą: legacy – transakcijos kopiją su pakeistu `scriptSig`, SegWit v0 – BIP 143 struktūrą, kuri papildomai įtraukia išleidžiamos išvesties sumą. Parašas niekada nepasirašo pats savęs.
- Bloko riba yra 4 000 000 WU, ne 4 MB: blokas 203 sveria 1453 WU.

### 8.4 `rpc_block.py`: blokas 203 ([`22_rpc_block.txt`](evidence/22_rpc_block.txt))

`getblock(labblock, 2)` grąžina visas dekoduotas transakcijas, todėl atskiro `getrawtransaction` kiekvienam txid nereikia.

| # | txid | Tipas | Išvesčių suma |
|---|---|---|---|
| 0 | `bc51c78a…05f2` | coinbase | 2 500 000 282 sat |
| 1 | `31d6a064…e4c4` | mokėjimas | 4 999 999 718 sat |
| | | **Iš viso** | **7 500 000 000 sat = 75 BTC** |

- 75 BTC **nėra** naujų monetų ar mokėjimų apimtis. Iš jų 48,99999718 BTC yra grąža atgal MIF, o 1 BTC – tikras mokėjimas. Naujų monetų tik 25 BTC.
- Coinbase = **subsidija 25 BTC + bloko mokesčiai 282 sat**. Subsidija 25 BTC, nes regtest atlygis mažėja perpus kas 150 blokų, o 203 // 150 = 1 halving. Mokesčiai coinbase'e sutampa su 8.3 apskaičiuotu mokesčiu – tai nepriklausoma patikra iš kitos pusės.
- Mainnet bloko 277316 (10322.07722534 BTC) palyginimas neatliktas: mainnet istorija neprieinama.

#### C. Antraštės ir hash atkūrimas

Iš `getblockheader(hash, true)` laukų pats serializuotas 80 baitų antraštės įrašas:

| Laukas | RPC reikšmė | Baitai (hex) |
|---|---|---|
| `version` | 0x30000000 | `00000030` (4 B, little-endian) |
| `previousblockhash` | `71023a56…27a380` | `80a32762…563a0271` (apversti 32 B) |
| `merkleroot` | `58495333…6cd955` | `55d96cfc…33534958` (apversti 32 B) |
| `time` | 1797496477 | `9d9e236b` |
| `bits` | `207fffff` | `ffff7f20` (perskaityta kaip 32 bitų skaičius, tada LE) |
| `nonce` | 0 | `00000000` |

```
mano 80 baitų: 0000003080a327629fe1…9d9e236bffff7f2000000000
RPC raw:       0000003080a327629fe1…9d9e236bffff7f2000000000   -> SUTAMPA
SHA256d apverstas: 37099648ec15e69d4e6df0b5055e25494cf32cc3cdea1db3635c4ba2aa0f1811
RPC hash:          37099648ec15e69d4e6df0b5055e25494cf32cc3cdea1db3635c4ba2aa0f1811 -> SUTAMPA
nonce + 1      ->  e523df3e299e8e7f8297bed60d173edda15f68a1d3d3a08178ff585e067d9adf
```

- Baitai ir hash sutampa; pakeitus vieną `nonce` bitą hash pasikeičia visiškai.
- **Papildomai (neprivaloma):** iš `bits 207fffff` atkurtas target `7fffff00…00`; hash `37099648…` < target, todėl PoW nelygybė tenkinama. Regtest target toks didelis, kad tinka beveik kiekvienas hash – todėl čia `nonce = 0`.
- Ta pati funkcija offline teste atkuria **mainnet bloko 100000** antraštę: hash `000000000003ba27aa200b1cecaad478d2b00432346c3f1f3986da1afd33e506` sutampa.
- **Ko tai neįrodo:** sutapęs hash rodo tik, kad antraštės laukai ir jų serializacija teisingi. Tai neįrodo, kad blokas galioja: netikrinamos transakcijos, parašai, Merkle šaknies atitikimas turiniui ar grandinės darbo kiekis.

### 8.5 Testai ([`24_tests.txt`](evidence/24_tests.txt))

`python -m unittest test_offline -v` – **7 testai, visi OK**, mazgo nereikia:

| Testas | Ką tikrina |
|---|---|
| `test_block_100000` | 80 baitų ir hash mainnet blokui 100000 |
| `test_nonce_changes_hash` | nonce pakeitimas keičia hash |
| `test_bad_hash_length_rejected` | ne 32 baitų maiša atmetama (`ValueError`), o ne tyliai „pataisoma“ |
| `test_segwit_payment_sizes` | `13_raw.hex` → weight/vsize/txid/wtxid = `14_decoded.json` |
| `test_legacy_sizes` | legacy: base = total, weight = 4·size, txid = wtxid |
| `test_fee_matches_wallet` | 282 sat = \|MIF `gettransaction.fee`\| |
| `test_sats_rejects_float_and_extra_precision` | `float` ir > 8 skaitmenų sumos atmetamos |

### 8.6 Išvados

1. Python per `RawProxy` pasiekia tą patį regtest mazgą kaip `bitcoin-cli` (`chain=regtest`, 18443, cookie).
2. Mokestis **282 sat** apskaičiuotas iš ankstesnės išvesties vertės ir sutampa su pinigine bei su coinbase surinktais mokesčiais. Tarifas 2,00 sat/vB.
3. Gavėjas yra išvestis `n = 1` – nustatyta pagal adresą, ne pagal poziciją.
4. SegWit ir legacy formulės `weight = 3·base + total`, `vsize = ceil(weight/4)` patvirtintos pačių serializuotais baitais; SegWit atveju `txid ≠ wtxid`, legacy – lygūs.
5. Bloko 203 išvesčių suma 75 BTC apima grąžą ir coinbase; naujų monetų tik 25 BTC.
6. Bloko antraštė savarankiškai atkurta baitas į baitą, hash sutampa, nonce pakeitimas jį keičia.

---

## 9. DI naudojimas

README struktūrą ir paaiškinimus padėjo parengti Claude (Anthropic). 3 dalyje Claude parašė Python programas ir testus; jų rezultatai patikrinti nepriklausomai: savarankiškai apskaičiuoti weight/vsize/txid/wtxid ir antraštės hash lyginami su mazgo RPC atsakymais (`assert`), mokestis – su pinigine ir coinbase mokesčiais, antraštės funkcija – su žinomu mainnet bloko 100000 hash. Visos skaitinės reikšmės paimtos iš `evidence/` failų ir patikrintos rankiniu būdu: mokesčio suma (50 − 48,99999718 − 1 = 0,00000282), `weight`/`vsize` formulė ir laiko žymų konvertavimas.
