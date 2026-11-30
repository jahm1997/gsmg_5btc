from bs4 import BeautifulSoup
import re

soup = BeautifulSoup(open('puzzles/gsmg_5btc/MAPA_GSMG.html', encoding='utf-8', errors='ignore'), 'html.parser')

for exp_id in range(632, 662):
    elem = soup.find(id=re.compile(r'^exp.*' + str(exp_id), re.I))
    if elem:
        t = elem.get_text(separator=' ', strip=True)[:140]
        print(f"Exp {exp_id} [{elem.get('id')}]: {t}")
    else:
        found = soup.find(string=re.compile(r'Exp[^\d]*' + str(exp_id) + r'\b', re.I))
        if found:
            print(f"Exp {exp_id} [text]: {found.strip()[:140]}")
        else:
            print(f"Exp {exp_id}: truly not found")
