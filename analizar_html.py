from bs4 import BeautifulSoup
import re

with open('original_article.html', 'r', encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')

article = soup.find('article') or soup
print('Título:', soup.title.string if soup.title else 'No title')

print('\n--- ENCABEZADOS ---')
for h in article.find_all(['h1', 'h2', 'h3', 'h4']):
    print(f'{h.name}: {h.get_text().strip()}')

print('\n--- IMAGENES Y CAPTIONS ---')
for fig in article.find_all('figure'):
    cap = fig.find('figcaption')
    cap_text = cap.get_text().strip() if cap else 'Sin caption'
    img = fig.find('img')
    alt = img.get('alt', '') if img else ''
    print(f'Alt: "{alt}" | Caption: "{cap_text}"')

print('\n--- TEXTO EN NEGRITA ---')
bolds = [b.get_text().strip() for b in article.find_all(['b', 'strong'])]
print('Total negritas:', len(bolds))
for i, b in enumerate(bolds):
    print(f'  {i+1}: {b}')

print('\n--- TEXTO EN CURSIVA (em, i) ---')
italics = [it.get_text().strip() for it in article.find_all(['em', 'i'])]
print('Total cursivas:', len(italics))
for i, it in enumerate(italics[:20]):
    print(f'  {i+1}: {it}')

