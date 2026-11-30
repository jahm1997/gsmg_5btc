from pathlib import Path

path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
html = path.read_text(encoding="utf-8")

# Revert dbbi
html = html.replace(
    '<div class="n ok" id="dbbi" data-to="firma" style="border-color:#10b981;border-left:4px solid #10b981;">',
    '<div class="n open" id="dbbi" data-to="firma" style="border-color:#38bdf8;border-left:4px solid #38bdf8;">'
)
html = html.replace(
    '<h4>dbbi — 91 · <span style="font-size:0.8em;color:#10b981;">RESUELTO ✓ · Dem 204–205</span></h4>',
    '<h4>dbbi — 91 · <span style="font-size:0.8em;color:#38bdf8;">EN AUDITORÍA BIDIRECCIONAL · Dem 204–205</span></h4>'
)

# Revert faed
html = html.replace(
    '<div class="n ok" id="faed" style="border-color:#10b981;border-left:4px solid #10b981;">',
    '<div class="n open" id="faed" style="border-color:#a855f7;border-left:4px solid #a855f7;">'
)
html = html.replace(
    '<h4>faed — 570 · <span style="font-size:0.8em;color:#10b981;">RESUELTO ✓ · Dem 204–205</span></h4>',
    '<h4>faed — 570 · <span style="font-size:0.8em;color:#a855f7;">EN AUDITORÍA BIDIRECCIONAL · Dem 204–205</span></h4>'
)

path.write_text(html, encoding="utf-8")
print("Revertidos dbbi y faed a 'class=n open' en MAPA_GSMG.html exitosamente!")
