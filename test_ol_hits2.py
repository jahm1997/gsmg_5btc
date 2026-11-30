import urllib.request
import json

url = 'https://openlibrary.org/search/inside.json?item_id=cosmicdualitymys0000time&q=soup'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        print("Claves en data:", list(data.keys()))
        hits = data.get('hits')
        print("Tipo de hits:", type(hits))
        if isinstance(hits, dict):
            print("Claves de hits dict:", list(hits.keys()))
            for k, v in list(hits.items())[:5]:
                print(f"Key {k}: {v}")
        elif isinstance(hits, list):
            for h in hits[:5]:
                print(h)
except Exception as e:
    print("Error:", e)

