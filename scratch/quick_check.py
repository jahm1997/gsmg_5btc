import re
import json

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

for name in ['abba1', 'agda', 'cfob', 'abba2', 'dbbi', 'faed']:
    m = re.search(r'id="' + name + r'".*?<h4>(.*?)</h4>', text, re.DOTALL)
    val = re.search(r'id="' + name + r'".*?<div class="val">(.*?)</div>', text, re.DOTALL)
    p = re.search(r'id="' + name + r'".*?<p>(.*?)</p>', text, re.DOTALL)
    print("="*40)
    print("BLOCK:", name)
    print("H4:", m.group(1).strip() if m else "?")
    print("VAL:", val.group(1).strip() if val else "?")
    print("P:", p.group(1).strip() if p else "?")
