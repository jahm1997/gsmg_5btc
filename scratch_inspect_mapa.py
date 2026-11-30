import re
from bs4 import BeautifulSoup

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    html = f.read()

soup = BeautifulSoup(html, 'html.parser')

for node_id in ['dbbi', 'faed', 'sietepiezas', 'yinyang', 'salph', 'abba1', 'agda', 'cfob', 'abba2']:
    el = soup.find(id=node_id)
    if el:
        print(f"=== NODE ID: {node_id} ===")
        print(el.get_text('\n', strip=True)[:1000])
        print("\n" + "="*40 + "\n")
