import urllib.request
import json
import urllib.parse

item = 'cosmicdualitymys0000time'
queries = ['soup', 'primordial', 'yin', 'yang', 'duality', 'opposites', 'baryon', 'lepton', 'quark', 'entropy']

for q in queries:
    url = f"https://openlibrary.org/search/inside.json?item_id={item}&q={urllib.parse.quote(q)}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            hits = data.get('hits', {}).get('hits', [])
            matching_hits = [h for h in hits if h.get('fields', {}).get('identifier', [''])[0] == item]
            print(f"Query '{q}': total hits = {len(hits)}, hits en {item} = {len(matching_hits)}")
            for mh in matching_hits:
                text_snippets = mh.get('highlight', {}).get('text', [])
                page_nums = mh.get('fields', {}).get('page_num', [])
                print(f"  -> Pagina: {page_nums}")
                for snip in text_snippets:
                    print(f"     Snippet: {snip.replace(chr(10), ' ')}")
    except Exception as e:
        print(f"Error en query '{q}': {e}")

