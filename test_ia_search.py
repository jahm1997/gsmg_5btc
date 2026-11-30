import urllib.request
import json
import urllib.parse

servers = ['ia800103.us.archive.org', 'archive.org']
item = 'cosmicdualitymys0000time'
subprefix = '/16/items/cosmicdualitymys0000time'

# El endpoint estandar de BookReaderSearch es BookReader/BookReaderSearch.php en el server de storage
queries = ['soup', 'yin', 'yang', 'duality']

for s in servers:
    for q in queries:
        url = f"https://{s}/BookReader/BookReaderSearch.php?itemPath={subprefix}&itemId={item}&query={urllib.parse.quote(q)}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = resp.read().decode('utf-8', errors='ignore')
                print(f"Server {s} Query '{q}': status {resp.status}, len={len(data)}")
                if len(data) > 0 and '<!DOCTYPE' not in data:
                    print("  Respuesta JSON:", data[:300])
                    break
        except Exception as e:
            print(f"Server {s} Query '{q}' Error: {e}")

