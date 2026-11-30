with open('puzzles/gsmg_5btc/gsmg_home.html', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re

# Buscar elementos ocultos o posicionados
print("=== ELEMENTOS CON HIDDEN O NONE ===")
hidden = re.findall(r'<[^>]*(?:hidden|display:\s*none|visibility:\s*hidden|opacity:\s*0)[^>]*>', text, re.I)
for h in hidden[:15]:
    print(" ", h)

# Buscar CSS relacionado con finale__link o finale__arrow
print("\n=== CSS DE finale__link Y finale__arrow ===")
css_matches = re.findall(r'[^{}]*finale__(?:link|arrow|date|title|copy)[^{}]*\{[^}]*\}', text)
for c in css_matches:
    print(c.strip())

# Buscar si hay algún comentario o atributo oculto en el div finale
print("\n=== BLOQUE HTML DE LA SECCIÓN FINALE ===")
finale_match = re.search(r'<section class="finale.*?</section>', text, re.DOTALL)
if finale_match:
    print(finale_match.group(0))

# Revisar si hay scripts adicionales o código que escuche eventos de teclas o clic
print("\n=== EVENT LISTENERS EN EL SCRIPT ===")
event_listeners = re.findall(r'addEventListener\([^)]*\)', text)
for el in event_listeners:
    print(" ", el)

