import re
from pathlib import Path

path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
html = path.read_text(encoding="utf-8")

# 1. Update id="dbbi"
# Replace class="n open" id="dbbi" with class="n ok" id="dbbi"
old_dbbi_head = '<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;">'
new_dbbi_head = '<div class="n ok" id="dbbi" data-to="firma" style="border-color:#10b981;border-left:4px solid #10b981;">'
assert old_dbbi_head in html, "old_dbbi_head not found"
html = html.replace(old_dbbi_head, new_dbbi_head)

# Replace dbbi title
old_dbbi_title = '<h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">Exp 367–406, 420, 423–427</span></h4>'
new_dbbi_title = '<h4>dbbi — 91 · <span style="font-size:0.8em;color:#10b981;">RESUELTO ✓ · Dem 204–205</span></h4>'
assert old_dbbi_title in html, "old_dbbi_title not found"
html = html.replace(old_dbbi_title, new_dbbi_title)

# 2. Update id="faed"
old_faed_head = '<div class="n open" id="faed" style="border-color:#a855f7;border-left:4px solid #a855f7;">'
new_faed_head = '<div class="n ok" id="faed" style="border-color:#10b981;border-left:4px solid #10b981;">'
assert old_faed_head in html, "old_faed_head not found"
html = html.replace(old_faed_head, new_faed_head)

old_faed_title = '<h4>faed — 570 · <span style="font-size:0.8em;color:#a855f7;">Exp 364, 378–381, 421–426</span></h4>'
new_faed_title = '<h4>faed — 570 · <span style="font-size:0.8em;color:#10b981;">RESUELTO ✓ · Dem 204–205</span></h4>'
assert old_faed_title in html, "old_faed_title not found"
html = html.replace(old_faed_title, new_faed_title)

# Save updated HTML
path.write_text(html, encoding="utf-8")
print("MAPA_GSMG.html actualizado exitosamente con dbbi y faed en VERDE (class='n ok')!")
