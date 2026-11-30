from bs4 import BeautifulSoup
import re

soup = BeautifulSoup(open('puzzles/gsmg_5btc/sowut.html', encoding='utf-8'), 'html.parser')
body_text = soup.get_text()

keywords = ['first hint', 'last command', 'rabbit', 'nest', 'close friends', 'better half', 'yinyang', 'yingyang', 'salphaseion', 'purple', 'command', 'fefefe', 'door']
for kw in keywords:
    matches = [m.start() for m in re.finditer(re.escape(kw), body_text, re.IGNORECASE)]
    print(f'=== Keyword "{kw}": {len(matches)} matches ===')
    for idx in matches:
        snippet = body_text[max(0, idx-80):min(len(body_text), idx+120)].replace('\n', ' ')
        print(f'   ...{snippet}...')

