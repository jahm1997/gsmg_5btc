import urllib.request, json

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read()

addr_lucy = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
addr_prize = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

url = f"https://blockstream.info/api/address/{addr_lucy}/txs"
txs = json.loads(get(url))
while len(txs) < 50:
    last_txid = txs[-1]["txid"]
    next_url = f"https://blockstream.info/api/address/{addr_lucy}/txs/chain/{last_txid}"
    try:
        more = json.loads(get(next_url))
        if not more: break
        txs.extend(more)
    except Exception:
        break

print(f"Total transactions for Lucy: {len(txs)}")

creator_txs = []
dust_txs = []

for t in txs:
    txid = t['txid']
    st = t.get('status', {})
    block = st.get('block_height')
    time_stamp = st.get('block_time')
    
    # check inputs
    inputs_addrs = [vin.get('prevout', {}).get('scriptpubkey_address') for vin in t.get('vin', [])]
    from_prize = any(a == addr_prize for a in inputs_addrs)
    
    # check output to Lucy
    out_val = sum(vout.get('value', 0) for vout in t.get('vout', []) if vout.get('scriptpubkey_address') == addr_lucy)
    
    if from_prize:
        creator_txs.append((block, time_stamp, out_val, txid, "FROM_PRIZE"))
    else:
        # Is it a large amount?
        if out_val >= 100000000: # >= 1 BTC
            creator_txs.append((block, time_stamp, out_val, txid, "LARGE_NON_PRIZE"))
        else:
            dust_txs.append((block, time_stamp, out_val, txid, inputs_addrs[:1]))

print("\n--- TRANSACCIONES REALES DEL CREADOR (Halvings / Fondos) ---")
for b, tm, val, txid, tag in creator_txs:
    print(f"Block: {b} | Time: {tm} | BTC: {val/1e8:.8f} ({val} sats) | Tag: {tag} | TxID: {txid}")

print(f"\n--- TRANSACCIONES EXTERNAS / DUST (Total: {len(dust_txs)}) ---")
print("Muestra de las primeras 5 txs de dust:")
for b, tm, val, txid, inp in dust_txs[:5]:
    print(f"  Block: {b} | Sats: {val} | From: {inp} | TxID: {txid[:16]}...")

