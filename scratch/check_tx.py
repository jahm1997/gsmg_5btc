import urllib.request
import json

url = "https://blockchain.info/rawaddr/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode())
        print("Address:", data.get("address"))
        print("Total TXs:", data.get("n_tx"))
        print("Total Received:", data.get("total_received") / 1e8, "BTC")
        print("Total Sent:", data.get("total_sent") / 1e8, "BTC")
        print("Final Balance:", data.get("final_balance") / 1e8, "BTC")
        print("\n--- Recent Transactions ---")
        for tx in data.get("txs", [])[:10]:
            print(f"TXID: {tx['hash']}")
            for inp in tx.get("inputs", []):
                prev = inp.get("prev_out", {})
                print(f"  IN:  {prev.get('value', 0)/1e8:.8f} BTC from {prev.get('addr')}")
                if "script" in inp:
                    print(f"       scriptSig: {inp.get('script')[:60]}...")
            for out in tx.get("out", []):
                print(f"  OUT: {out.get('value', 0)/1e8:.8f} BTC to {out.get('addr')}")
                if "script" in out:
                    print(f"       scriptPubKey: {out.get('script')}")
except Exception as e:
    print("Error:", e)
