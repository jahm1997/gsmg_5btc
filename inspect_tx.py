import urllib.request
import json
from datetime import datetime

txid = 'be5c8947a6f245c029a155c1d6fe2ea16d683482f87cadddc5e25c69ab14be9e'
url = f'https://mempool.space/api/tx/{txid}'

try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as resp:
        tx = json.loads(resp.read().decode())
        print('TXID:', txid)
        vin = tx.get('vin', [])
        for i, inp in enumerate(vin):
            prev = inp.get('prevout', {})
            print(f"Input {i}: {prev.get('scriptpubkey_address')} ({prev.get('value')/1e8} BTC)")
        vout = tx.get('vout', [])
        for o, out in enumerate(vout):
            print(f"Output {o}: {out.get('scriptpubkey_address')} ({out.get('value')/1e8} BTC)")
except Exception as e:
    print('Error tx detail:', e)

