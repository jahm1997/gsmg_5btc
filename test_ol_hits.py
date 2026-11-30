import urllib.request
import json

url = 'https://openlibrary.org/search/inside.json?item_id=cosmicdualitymys0000time&q=soup'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        hits = data.get('hits', [])
        print(f"Total hits para 'soup': {len(hits)}")
        for i, h in enumerate(hits[:5]):
            print(f"--- Hit {i+1} (Pagina: {h.get('page')}) ---")
            print("Snippet:", h.get('text'))
            print("Match:", h.get('match'))
except Exception as e:
    print("Error:", e)

