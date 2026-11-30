import re

with open('Trithemius_Coinmonks_Medium.mhtml', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

print("Buscando captions e imagenes:")
captions = re.findall(r'<figcaption.*?>([\s\S]*?)</figcaption>', text)
for c in captions:
    clean = re.sub(r'<[^>]+>', '', c).strip()
    print("Caption:", clean)

alts = re.findall(r'<img [^>]*alt=[\"\'](.*?)[\"\']', text)
for a in alts:
    print("Alt:", a)

