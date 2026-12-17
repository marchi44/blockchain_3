# Bitcoin duomenų analizė
## BitcoinCore mazgo paleidimas
- OS : Windows 11
- bitcoind versija: v31.0.0
- bitcoin-cli versija: v31.0.0

### Paleidimo komandos:
```
$lab_dir = "$env:USERPROFILE\bitcoin-regtest-mif"
New-Item -ItemType Directory -Force $lab_dir | Out-Null

Start-Process -FilePath "$bin\bitcoind.exe" -ArgumentList "-regtest","-datadir=$lab_dir" -WindowStyle Minimized

function rcli { & "$bin\bitcoin-cli.exe" -regtest "-datadir=$lab_dir" @args }
rcli -rpcwait getblockchaininfo
```

### Blockchain info:
```
{
  "chain": "regtest",
  "blocks": 0,
  "headers": 0,
  "bestblockhash": "0f9188f13cb7b2c71f2a335e3a4fc328bf5beb436012afca590b1a11466e2206",
  "bits": "207fffff",
  "target": "7fffff0000000000000000000000000000000000000000000000000000000000",
  "difficulty": 4.656542373906925e-10,
  "time": 1296688602,
  "mediantime": 1296688602,
  "verificationprogress": 1.996795857501627e-06,
  "initialblockdownload": true,
  "chainwork": "0000000000000000000000000000000000000000000000000000000000000002",
  "size_on_disk": 293,
  "pruned": false,
  "warnings": [
  ]
}

rcli getconnectioncount -> 0

rcli getnetworkinfo ->:
{
  "version": 310000,
  "subversion": "/Satoshi:31.0.0/",
  "protocolversion": 70016,
  "localservices": "0000000000000c09",
  "localservicesnames": [
    "NETWORK",
    "WITNESS",
    "NETWORK_LIMITED",
    "P2P_V2"
  ],
  "localrelay": true,
  "timeoffset": 0,
  "networkactive": true,
  "connections": 0,
  "connections_in": 0,
  "connections_out": 0,
  "networks": [
    {
      "name": "ipv4",
      "limited": false,
      "reachable": true,
      "proxy": "",
      "proxy_randomize_credentials": false
    },
    {
      "name": "ipv6",
      "limited": false,
      "reachable": true,
      "proxy": "",
      "proxy_randomize_credentials": false
    },
    {
      "name": "onion",
      "limited": true,
      "reachable": false,
      "proxy": "",
      "proxy_randomize_credentials": false
    },
    {
      "name": "i2p",
      "limited": true,
      "reachable": false,
      "proxy": "",
      "proxy_randomize_credentials": false
    },
    {
      "name": "cjdns",
      "limited": true,
      "reachable": false,
      "proxy": "",
      "proxy_randomize_credentials": false
    }
  ],
  "relayfee": 0.00000100,
  "incrementalfee": 0.00000100,
  "warnings": [
  ]

  localadresses pašalinti dėl privatumo apsaugos
}
```

## Regtest laboratorija
### Piniginių tinkle sukūrimas
```
rcli -named createwallet wallet_name=MIF load_on_startup=true
rcli -named createwallet wallet_name=student load_on_startup=true

$miner     = rcli -rpcwallet=MIF     getnewaddress "mining"  "bech32"
$recipient = rcli -rpcwallet=student getnewaddress "payment" "bech32"

rcli generatetoaddress 101 $miner
rcli -rpcwallet=MIF getbalances
```

### "rcli generatetoadress 101 $miner" output
```
[
  "2550336c286a6641aa5a786e411936911f4cb256834ee7ce0712f9e97489a93f",
  "7386c901e26bf91eab4649f731c1ba5dd1d4e00bf7c9815cd262bb02a406703d",
  "3d9fe6ac4be3f776351b2b199cfcff48444474637dfb297ac35c76ac4e053464",
  "1eb513da70b3054a3a94bff2dfa11b5d89c6f0a1f5d43353b13c7fa3d7237847",
  "4e4246aec3e96d5330688b1f86c3544096df9ea8a84fc1ccc69d09c31ea3b1b5",
  "3ee32b22fed6ff1febbb3320f8c30f7f166daacf9c3c70ae5f235a9ac32754cf",
  "72233515da4c2f56993eec254cdc925328b84cab803df466133a33c4ae6a22f2",
  "2412569f2466982061e6324eb728e42b60fbdffe6f8fc2e2000d4329eeb8bcff",
  "662921af641e339850007ddf0985c43370fc3f85be2b6922f60f8166e84826b8",
  "37af90c27e9181a3cbf87557a42156585633855ada07a1c19803c8d1c2a169ff",
  "5a30c06846d181647610f382d0088d082931a6f37407c4cb11cbbe07ea73401f",
  "41cd55bed09ba8ddb62de2065b618e43345733a779dfd1b0b78faf01efe3d4ad",
  "601958ff7b8bf9c0560bfc03f9471815c43ddc613cbfb7a9c9288daafb0c81d7",
  "1b019ae44622392512a8002d3bcd844842a7dd0847df0689cb22084cd824a9a7",
  "56bdf1af6b56655954f599f3d513396caacbae3e314ea3ba019b39e9a716efe5",
  "2db0dbe69302628a7893164e553e13fa87d140df9b1bf8fec2c017dea42a2a6c",
  "27abb0980013ccb2cbccc7017b0b475460f6ec0754872a2bc8d269deef4892c3",
  "480d294159dc0b96ed1a3f9e5bbc34312f6e6c8d6295ca603acf5de0d01bec40",
  "0544e5be28b71d74bd45375c3fc405873220a67f5db83c8ea60654047429567b",
  "02bd783d23cebdbd72cf20bb85d4751a9a928363ab9cfe7d3029118bbdafded4",
  "345dc212adddd597bd1ed50c89ae162252c520e494e4a2140616404e5cb2c86c",
  "0ff0c1afbbd0f9f2ddb2e3578bbfbfc694694a27219c191cc2a1f7a61aa8636e",
  "7773a0f40d05117217200129956b6c711bc6d9c49efa7b6eb033e543cc9d1a23",
  "0efe9f0e46c54aeb0827ac6ffc69be3bea47d666ddd982bd9705ac6019d8540e",
  "7e20213ddd49b0b732b9410deba600d2c7574ae9f40652f7688846d11033486b",
  "6ff733e65bfa30ec70daf33bc721710cab83c114a09c4043be4ab1d2fe13d2a0",
  "792754c23c3da18c78841ec4c54738835ec65cebc27f0ae76fbbc52701945f8a",
  "7b25f32d1eea74fc5ed93d18d171f7a08cf36888fb85b4e0ce88ba3e534d6f4e",
  "31d400a97658fdb2a06a2ad7e0a4368661b6f3d988e37eb7a89adc9be1bc6219",
  "38b658d94b6a077369a3fc200df035d715891f866a6d9e5877a4e47b9ab66b6a",
  "38597a42d28580eb8101d545d160e15ddb6673385b363cf007a72249389a542f",
  "2e28cf351dbabf850de0a4c01ff0f5fc333fd6a272ddad3a812c0b21f01499dd",
  "781d3d0f2856bf45837be15b13f5e636ab51bfb29c8e4d6a1107abaa45642335",
  "604c5af4e48c609703fa0a3be993f9d70503b8360ea8c5feb110dc79d874d715",
  "7d15db7467d0fbb90502ad455c20914b5ebcb3c3c46e68fad878c1a577d56a03",
  "74cdfa24fb9cbd219606ef509bd59db814d984bf45246f18aef210f7f9b6209f",
  "42377be437fc3d3a82f685ab557f992f39ffc9a3a5cc1f6051bde5078210fc13",
  "56b547647a40c246b50c3b5a91db747c331a76ce797569b49c023f56b61dab77",
  "0ac806861a25a1c6f15668f347113518dea887080d84bda5ce5da0962f139562",
  "617bf39eb2393872d13ce71554f05f81eb75e04b0522431fd29b700bf1fa1406",
  "13a119ce34cbca6c2e2182f1aba22f72684313cb1fa0ba1f15c5d9d98ec53c55",
  "68eb882136eaf00801fd495206091dd170e55d81a52a45254e2d77863729112c",
  "44a6d1049ab119ddfad6eb033587261042480871110298dba30781366de1d47c",
  "123c80a4201bc76184c983c69282ab3106a96eabf91517567230b3d792a60fb3",
  "6c9b066d66388be94afc3d31706e5ed6ad91ea8eb723b7b5e8ebf612897b6a5d",
  "73df3542210d1c5c35bd73b29c2e981d1268d37197f4acdf9cb1fe133811885a",
  "000a6e7f2e9363fa4f413904ef7745eb5b90b14d4599ef29c2bb331f3165f598",
  "1dc6b91a2601517a8f8def62ad23a12e3c68e74e09948ffe02d5891713bc6145",
  "2134c80c5982501ad5d2fd98fc0780e992fa6c29528f63b438b987b43df10a62",
  "374c47d9d47ef132e18e2bed3f3b9ff1ab0fdb47711680fa6600d07b30cc7797",
  "742bb241c7922d94c19d1d42ea24e991ee1cd330372988038a6f3a03cb7ecbf5",
  "39bb5624bb0848d8119002179b24a454b1418d7bac80e61401a5bcb15c247752",
  "3a43b05e780e2be5a466476551dd718be013058b316d9cab9d054b89589118c2",
  "44a02f5706d53d1220b3ea455bc079bb2fa2c5702538e80651505d0c95569f40",
  "1253db86f16a7816990724e59fe849dd46f765b2bc8983e61f8149752bf0652c",
  "3075f5c9109e9d7695baa81b9856dc9528567222bc8a4e7ea3eec4c3f86bf7b9",
  "49ca57fdafb8a13545ced2a0729a5ebda6a68d345580748171ebcc62c5f5fa17",
  "7f3765ba13f02cb26ab796b13008ba4f660f3d7d2caed4ad9362e8ef7d2a6b37",
  "35c319908779aa5aa1e4b4aceb4f012a6715a3f371a268e7c0c0b06cfc2c5fc7",
  "6174b5d21621ff07185894f9ced2901a293a7c4ea80596deb82f0a088ba4a778",
  "2a47df913a30f4b971c8edeb4b027f93a9060b57d83dac73f74b93ca32d17551",
  "1d823493ff351e8c1dca833c0f96d182b7cb69a9c88f0aabf410c5d6cb9e03c9",
  "1b69faf4e548d3c3cf2f672a358153bd0e5fd4e606d254826051ee2cb5a453ef",
  "0559d88341fe6d48ef857ecebe799a1eaf3cbf084791b054a88ffd89ea946f54",
  "150b4683d1056fd830ece18d9acce5ee913652d1f02802b1de94e675469ef43a",
  "186512818c64349b64572de85479d2ea6e1ea8a99b9a84d9024f89cb4132e8c9",
  "3e1a37bf1fa4d9bbff007d37e5ab0fee4b660fa9e950f652fbd6499c034e265d",
  "4c4cdd179b83ded4ea18742943301b173b1230bbf72bca47e84d7c111d86f12c",
  "70cfedf322115e15fb397ca384ed94f5a56ef7b9152b94828bbe1dc9319dcd3d",
  "32815225e7d6232aa5afd147fd3c0d7db754b71e8ff868169b4d0061a8256cdc",
  "3e2912e0158eb030bc831aff4fb3f4135a2d197919641b5713cb639e5811b183",
  "5c41d8e47ece8cb94b023408954e147c9240bcd0e587d74da6251b15ae9b26d6",
  "78eac0e6811830521079e21ffd18a23bbc8fbc4d4284e86b1ec64f2ae0d56099",
  "6a3c692e4e566419263125f75469475b1a1e29c1d92a1ccebce757ea2c6fb34b",
  "2c806a702348f1e0767b5b40074a34140fcf39e5049cd7e43f95e2d5ba4c2482",
  "72ee84bbfc06c0cddcf5292761ca58b12da53cb42d008d5940faecd1f8c32296",
  "2d41b88018f410079dba73b425072f351e090a23543966c0272ae0c1a51c6ec2",
  "7d5daaf61a70610cff1080a4b0731a1fe6f21b24a405bf60da0ae84daf8503ba",
  "6a14a10fd27bb114b846ac2a9ea3632486a9dd19248dd89dcbc9f3ade1980d8f",
  "129cb81e401380a734f578e05b6744a8450d9076a9b028055e99a9ef378f483b",
  "2183ad736dd475c06d404d7b0fc68696b21c273bb2c8230fe22f5dc8b1498147",
  "2da4859246b27f61ea09786de3c5e3a290278fe424e55c7b74c2c664b929a8e0",
  "1b1cedef28a20457590db3e107f6fa97eb16051e881d2213f2109c85b222674d",
  "67e752f59e1b07d2ef8412b69dba2ee86da5bd3f64829976d707922a282a05eb",
  "6630013ea5c4d904cc6ac37511e8a030f594f9e567e0cc97a12c0c277f8a0f6d",
  "55ddc01ada4fbf07e43b312f7626339493de712cbd0fe10a3f20bf71c36ca31b",
  "77c8ddb3e5e5fd17f981d68d66af722c26df87bd83f3ab95757c18dd1fb0b719",
  "7b1bd14bceec1e3dd4091bffaf3db7932fd9b28965a303d1c710a7a1eca6c77d",
  "4644f0592cbb946624b4f9ebc6764844c3321d8c89626a1c0b54f9d46f07b3d1",
  "1a62cf084f1baf1ce397561e8b8cb173fef053e6392447f5ef7c814f7726cc79",
  "5f6f4a3642b2f50cb3c8842d42ced378a905173b837bf61ffeef08f2d9fd1c57",
  "7413e41e25b59aff34162f9fe2729c80feaff1a45bea9d1159c76614fa0c2a5f",
  "0b9fa7852c8904bda1033bd6db678bdb326ffee2fdbf0e0de0aaeb7e40e2b091",
  "6e2358e0d1d34af7d57e6d232a1c156d817def168b10cdbd140ced5169aca30f",
  "063ebb3d120405673f69423ba1dfa73bf5a42fc9342d3556150cf1f11def00a3",
  "44ea84e70c902d1629f599156c3803dab15f3d5f1189885e2cd5521cfa55c7a5",
  "01255cb56588783c73fe3adc0472e442629df16dcb970854491200052ae0d006",
  "0a9408e0f645a5a551e897a4a95ba769f9d4c200e50bc10ccadf30bdc40131c3",
  "54468585b9206d124bc6b007d210411b6179ac31da1a7f86cb60600830314339",
  "1266186493c0f520b557f8d79bbe5640bbacf3607c9566ea64561f9e36804075",
  "33f93907fc74d643a13b623a90bed0eb03493e080ded04c2c5cc53533ec9f227"
]
```

### "rcli -rpcwallet=MIF getbalances" output

```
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
- Kaip ir tikėtasi pagal užduoties aprašymą, gautos reikšmės trusted=50, immature=5000