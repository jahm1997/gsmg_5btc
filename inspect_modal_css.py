with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's find where id="mb" is defined in HTML
idx = text.find('id="mb"')
print('id="mb" around:')
print(text[idx-100:idx+300])

# And let's find the CSS for .modal, .modal-full, #mb
print('\nCSS around modal:')
import re
for m in re.finditer(r'#mb|\.modal', text):
    start = max(0, m.start() - 30)
    end = min(len(text), m.end() + 100)
    print(text[start:end])

