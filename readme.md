# Bitcoin duomenų analizė
## BitcoinCore mazgo paleidimas
- OS : Windows 11
- bitcoind versija: v31.0.0
- bitcoin-cli versija: v31.0.0

Paleidimo komandos:
```
$lab_dir = "$env:USERPROFILE\bitcoin-regtest-mif"
New-Item -ItemType Directory -Force $lab_dir | Out-Null

Start-Process -FilePath "$bin\bitcoind.exe" -ArgumentList "-regtest","-datadir=$lab_dir" -WindowStyle Minimized

function rcli { & "$bin\bitcoin-cli.exe" -regtest "-datadir=$lab_dir" @args }
rcli -rpcwait getblockchaininfo
```

Blockchain info:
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
  "localaddresses": [
    {
      "address": "2a00:809:38b:6d3d:30e1:b6a5:6195:6d1a",
      "port": 18444,
      "score": 1
    },
    {
      "address": "2a00:809:38b:6d3d:dce3:8d12:6c46:2acd",
      "port": 18444,
      "score": 1
    }
  ],
  "warnings": [
  ]
}
```