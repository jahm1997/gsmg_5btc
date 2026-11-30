import urllib.request, json

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read()

addr = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
# Fetch all txs or last txs
# In blockstream API, to get earlier txs, we pass the last txid
url = f"https://blockstream.info/api/address/{addr}/txs"
txs = json.loads(get(url))
print(f"Total returned in first batch: {len(txs)}")

# Let's paginate to the very first tx
while len(txs) > 0 and len(txs) < 50:
    last_txid = txs[-1]["txid"]
    next_url = f"https://blockstream.info/api/address/{addr}/txs/chain/{last_txid}"
    try:
        more = json.loads(get(next_url))
        if not more: break
        txs.extend(more)
    except Exception as e:
        print("error paginating:", e)
        break

print(f"Total txs fetched: {len(txs)}")
# Sort by block_height ascending
txs_sorted = sorted([t for t in txs if t.get('status', {}).get('confirmed')], key=lambda x: x['status']['block_height'])

print("\n--- PRIMERAS 5 TRANSACCIONES HISTÓRICAS DE LUCY (17ucy1...) ---")
for t in txs_sorted[:5]:
    st = t['status']
    print(f"Block: {st.get('block_height')} | Time: {st.get('block_time')} | TxID: {t['txid']}")
    # Look at outputs to 17ucy1...
    for out in t.get('vout', []):
        if out.get('scriptpubkey_address') == addr:
            print(f"  --> Value: {out.get('value')} satoshis ({out.get('value')/1e8:.8f} BTC)")

