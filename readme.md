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

## 8. DI naudojimas

README struktūrą ir paaiškinimus padėjo parengti Claude (Anthropic). Visos skaitinės reikšmės paimtos iš `evidence/` failų ir patikrintos rankiniu būdu: mokesčio suma (50 − 48,99999718 − 1 = 0,00000282), `weight`/`vsize` formulė ir laiko žymų konvertavimas.
