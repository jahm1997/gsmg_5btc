with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print("Longitud total:", len(text))

# 1. Comentarios HTML <!-- ... -->
import re
comments = re.findall(r'<!--(.*?)-->', text, re.DOTALL)
print(f"\n=== Comentarios HTML ({len(comments)}) ===")
for c in comments:
    print("COMMENT:", c.strip())

# 2. Todos los data attributes (data-*)
data_attrs = re.findall(r'data-[a-zA-Z0-9_-]+="[^"]*"', text)
print(f"\n=== Data attributes ({len(data_attrs)}) ===")
for da in set(data_attrs):
    print("DATA ATTR:", da)

# 3. Metadatos del <head>
head_match = re.search(r'<head>(.*?)</head>', text, re.DOTALL)
if head_match:
    print(f"\n=== Head contents ===")
    for line in head_match.group(1).splitlines():
        line = line.strip()
        if line and not line.startswith('<style'):
            print("  ", line)

# 4. Todos los textos en los elementos del body
from bs4 import BeautifulSoup
soup = BeautifulSoup(text, 'html.parser')
print("\n=== Todos los textos visibles / en nodos ===")
for tag in soup.find_all(['h1', 'h2', 'h3', 'p', 'span', 'a', 'div']):
    # si tiene texto directo
    t = tag.get_text(strip=True)
    if t and len(t) < 100:
        cls = tag.get('class', [])
        id_ = tag.get('id', '')
        # filtrar repetitivos
        # print(f"[{tag.name} id='{id_}' class='{cls}'] {t}")

# 5. Buscar cualquier cadena sospechosa o hex o base64
print("\n=== Posibles cadenas Base64 o Hex en el archivo ===")
words = re.findall(r'[a-zA-Z0-9+/=]{16,}', text)
for w in set(words):
    if not w.startswith('data:') and not 'terminal' in w.lower() and not 'particle' in w.lower() and not 'rgba' in w.lower():
        print("CANDIDATE LONG STRING:", w)

