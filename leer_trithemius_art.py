from bs4 import BeautifulSoup

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\trithemius_0.03btc\original_article.html', 'r', encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')

print('Title:', soup.title.string if soup.title else '')

# Find all figures / img captions / paragraphs
for fig in soup.find_all('figure'):
    cap = fig.find('figcaption')
    img = fig.find('img')
    print('FIGURE:', cap.get_text() if cap else 'No caption', 'src:', img.get('src')[:50] if img else 'No img')

# Find mentions of buddha, gold, etc.
for p in soup.find_all(['p', 'h1', 'h2', 'h3']):
    t = p.get_text()
    if any(k in t.lower() for k in ['buddha', 'buda', 'ingot', 'sycee', 'gold', 'crayon', 'pencil', 'indent', 'figura', 'circle']):
        print('P MATCH:', t[:120])

