import urllib.request
import re

url = 'https://gsmg.io/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

with open('gsmg_home.html', 'w', encoding='utf-8') as f:
    f.write(html)

print("HTML guardado en gsmg_home.html. Longitud:", len(html))

# Analizar contenido interactivo
scripts = re.findall(r'<script.*?>([\s\S]*?)</script>', html)
print(f"Total scripts: {len(scripts)}")
for i, s in enumerate(scripts):
    print(f"--- SCRIPT {i} (len {len(s)}) ---")
    lines = s.splitlines()
    for l in lines:
        l_low = l.lower()
        if any(k in l_low for k in ['rabbit', 'terminal', 'finale', 'claim', 'solve', 'secret', 'token', 'post', 'fetch', 'input', 'eventlistener', 'click', 'submit', 'key']):
            print("  ", l.strip()[:120])

