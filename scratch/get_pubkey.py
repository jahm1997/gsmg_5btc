import urllib.request
import json

url = "https://blockchain.info/rawaddr/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe?limit=50&offset=0"
for offset in [0, 50, 100]:
    url = f"https://blockchain.info/rawaddr/1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe?limit=50&offset={offset}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for tx in data.get("txs", []):
                if tx.get("result", 0) < 0:
                    print(f"Outgoing TX: {tx.get('hash')} time: {tx.get('time')}")
                    for inp in tx.get("inputs", []):
                        if inp.get("prev_out", {}).get("addr") == "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe":
                            script = inp.get("script", "")
                            print("  Input script hex:", script)
                            # Parse script: 0x47-0x49 len sig + sig + 0x21 or 0x41 len pubkey + pubkey
                            b = bytes.fromhex(script)
                            sig_len = b[0]
                            sig = b[1:1+sig_len]
                            pk_len = b[1+sig_len]
                            pk = b[2+sig_len:2+sig_len+pk_len]
                            print("  Extracted Public Key:", pk.hex(), "len:", len(pk))
                            break
    except Exception as e:
        print("Error at offset", offset, ":", e)
