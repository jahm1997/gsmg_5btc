import urllib.request
import json
from datetime import datetime

addr = '1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe'
url = f'https://mempool.space/api/address/{addr}/txs'

try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        txs = json.loads(resp.read().decode())
        spends = []
        for tx in txs:
            for inp in tx.get('vin', []):
                if inp.get('prevout', {}).get('scriptpubkey_address') == addr:
                    spends.append((tx, inp.get('prevout', {}).get('value', 0)))
        print(f"Transacciones que GASTARON desde {addr}: {len(spends)}")
        for s, val in spends:
            status = s.get('status', {})
            dt = datetime.fromtimestamp(status.get('block_time')) if status.get('block_time') else 'Unconfirmed'
            print(f"TXID: {s.get('txid')} | Fecha: {dt} | Valor gastado: {val/1e8} BTC")
            for out in s.get('vout', []):
                print(f"  -> Destino: {out.get('scriptpubkey_address')} ({out.get('value')/1e8} BTC)")
except Exception as e:
    print('Error:', e)

