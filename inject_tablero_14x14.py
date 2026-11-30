"""
Script para inyectar el Tablero Unificado 14x14 visual e interactivo en MAPA_GSMG.html
"""
import sys

# Matriz 14x14 unificada
matrix_rows = [
    ['F', 'I', 'N', 'C', 'A', 'S', 'E', 'Y', 'O', 'U', 'M', 'A', 'N', 'A'],
    ['d', 'U', 'G', 'E', 'T', 'O', 'C', 'R', 'A', 'C', 'K', 'T', 'H', 'I'],
    ['b', 'b', 'B', 'S', 'T', 'H', 'E', 'P', 'R', 'I', 'V', 'A', 'T', 'E'],
    ['b', 'i', 'g', 'C', 'K', 'E', 'Y', 'S', 'B', 'E', 'L', 'O', 'N', 'G'],
    ['i', 'h', 'g', 'h', 'D', 'T', 'O', 'H', 'A', 'L', 'F', 'A', 'N', 'D'],
    ['b', 'a', 'e', 'h', 'f', 'O', 'B', 'E', 'T', 'T', 'E', 'R', 'H', 'A'],
    ['f', 'b', 'g', 'e', 'd', 'b', 'R', 'L', 'F', 'A', 'N', 'D', 'T', 'H'],
    ['b', 'e', 'e', 'b', 'h', 'b', 'f', 'A', 'E', 'Y', 'A', 'L', 'S', 'O'],
    ['h', 'b', 'b', 'h', 'b', 'f', 'b', 'c', '.', 'N', 'E', 'E', 'D', 'F'],
    ['c', 'e', 'e', 'h', 'e', 'c', 'e', 'b', 'b', 'L', 'U', 'N', 'D', 'S'],
    ['c', 'i', 'b', 'f', 'f', 'c', 'e', 'e', 'f', 'g', 'E', 'T', 'O', 'L'],
    ['b', 'h', 'b', 'b', 'f', 'c', 'g', 'd', 'b', 'i', 'e', 'T', 'I', 'V'],
    ['e', 'b', 'g', 'a', 'c', 'g', 'g', 'c', 'f', 'g', 'e', 'a', 'H', 'E'],
    ['g', 'e', 'e', 'b', 'd', 'b', 'e', 'i', 'f', 'b', 'e', 'b', 'e', 'I']
]

fixed_points = {
    (2, 13): "E (Fila 2 Col 13 | Reflejo en Col 13: FEED)",
    (13, 2): "e (Fila 13 Col 2 | Transp de (2, 13))",
    (4, 7): "H (Reflejo del Ancla #FEFEFE (7,4) Pata del Conejo | Centro de YOUWON-DESK)",
    (7, 4): "h (Ancla #FEFEFE Pata del Conejo en Fase 0 | Transp de (4, 7))",
    (4, 10): "F (Hal & Fran FINNEY | Fila 4)",
    (10, 4): "f (Transp de Fila 4 Col 10)",
    (4, 13): "D (TO HALF AN'D' | Fila 4 Col 13)",
    (13, 4): "d (Transp de Fila 4 Col 13)",
    (5, 6): "B (BETTERHALF | Fila 5 Col 6)",
    (6, 5): "b (Transp de (5, 6))",
    (8, 13): "F (FUNDS | Fila 8 Col 13 | Parte de FEED)",
    (13, 8): "f (Transp de Fila 8 Col 13)",
    (12, 13): "E (TO LIVE | Fila 12 Col 13 | Cierre de FEED)",
    (13, 12): "e (Transp de Fila 12 Col 13)"
}

primes_blue = {(0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (8, 13), (4, 1), (6, 3), (7, 0), (8, 5), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)}
primes_yellow = {(0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9)}

# Construir tabla HTML
html_table = []
html_table.append('<div class="law" id="tablero-unificado-14x14-visual" style="border-color:#38bdf8;background:rgba(15,23,42,0.85);margin-top:25px;margin-bottom:25px;padding:20px;border-radius:10px;box-shadow:0 0 30px rgba(56,189,248,0.2);">')
html_table.append('  <div style="display:flex;align-items:center;justify-content:space-between;border-bottom:2px solid #1e293b;padding-bottom:12px;margin-bottom:16px;">')
html_table.append('    <div>')
html_table.append('      <h3 style="color:#38bdf8;margin:0;font-size:1.4em;display:flex;align-items:center;gap:10px;">')
html_table.append('        <span>🏛️</span> <span>EL TABLERO UNIFICADO 14 &times; 14 (196 CELDAS): HALF &harr; VIC &harr; BETTERHALF</span>')
html_table.append('      </h3>')
html_table.append('      <p style="color:#94a3b8;font-size:12.5px;margin:4px 0 0 0;">')
html_table.append('        Tri&aacute;ngulo Superior: <b>$M_{91}$ (Half)</b> &bull; Diagonal Principal: <b>FUBCDORA.LETHI (14)</b> &bull; Tri&aacute;ngulo Inferior: <b><code>dbbi</code> (BetterHalf)</b>')
html_table.append('      </p>')
html_table.append('    </div>')
html_table.append('    <span style="background:#0284c7;color:#fff;font-size:11px;font-weight:bold;padding:4px 10px;border-radius:20px;letter-spacing:1px;">14 &times; 14 = 196 CELDAS</span>')
html_table.append('  </div>')

html_table.append('  <!-- Contenedor scroll horizontal para la matriz -->')
html_table.append('  <div style="overflow-x:auto;margin:15px 0;padding:5px 0;">')
html_table.append('    <table style="border-collapse:separate;border-spacing:3px;margin:0 auto;font-family:\'Courier New\', Courier, monospace;font-size:13px;text-align:center;">')

# Cabecera de columnas
html_table.append('      <thead>')
html_table.append('        <tr>')
html_table.append('          <th style="padding:4px 6px;color:#64748b;font-size:11px;">R \\ C</th>')
for c in range(14):
    html_table.append(f'          <th style="padding:4px 6px;color:#94a3b8;font-size:11px;font-weight:600;">{c:02d}</th>')
html_table.append('        </tr>')
html_table.append('      </thead>')
html_table.append('      <tbody>')

for r in range(14):
    html_table.append('        <tr>')
    html_table.append(f'          <td style="padding:4px 6px;color:#94a3b8;font-size:11px;font-weight:600;">{r:02d}</td>')
    for c in range(14):
        ch = matrix_rows[r][c]
        is_diag = (r == c)
        is_upper = (r < c)
        is_lower = (r > c)
        is_fixed = (r, c) in fixed_points
        is_paw_center = (r == 4 and c == 7) or (r == 7 and c == 4)
        is_blue = (r, c) in primes_blue
        is_yellow = (r, c) in primes_yellow

        # Estilo de celda
        style = ["width:34px;height:34px;border-radius:4px;position:relative;cursor:pointer;transition:transform 0.15s, box-shadow 0.15s;"]
        
        # Dominio
        if is_diag:
            style.append("background:#d97706;color:#ffffff;font-weight:900;border:2px solid #fbbf24;box-shadow:0 0 8px rgba(245,158,11,0.6);")
            domain_desc = "Diagonal VIC (14 chars)"
        elif is_upper:
            style.append("background:rgba(16,185,129,0.18);color:#6ee7b7;font-weight:700;border:1px solid #059669;")
            domain_desc = "Triángulo Superior: M91 (Half - Texto Inglés)"
        else:
            style.append("background:rgba(56,189,248,0.14);color:#7dd3fc;font-weight:600;border:1px solid #0284c7;")
            domain_desc = "Triángulo Inferior: dbbi (BetterHalf - Base 9 en Cols)"

        # Puntos fijos
        if is_fixed:
            style.append("box-shadow:inset 0 0 0 2px #f43f5e, 0 0 10px rgba(244,63,94,0.5);color:#fff;background:rgba(225,29,72,0.35);font-weight:900;")

        # Pata de conejo / Centro YOUWON
        if is_paw_center:
            style.append("box-shadow:inset 0 0 0 2px #ffffff, 0 0 16px #38bdf8;border:2px solid #ffffff;background:rgba(56,189,248,0.45);color:#ffffff;font-weight:900;")

        # Badges para primos
        badge = ""
        if is_blue:
            badge = '<span style="position:absolute;top:1px;right:2px;font-size:7px;color:#38bdf8;">🔵</span>'
        elif is_yellow:
            badge = '<span style="position:absolute;top:1px;right:2px;font-size:7px;color:#facc15;">🟡</span>'

        if is_paw_center:
            badge = '<span style="position:absolute;top:1px;right:2px;font-size:9px;color:#fbbf24;">★</span>'

        # Tooltip interactivo
        tooltip = f"[{r:02d}, {c:02d}] = '{ch}' | {domain_desc}"
        if is_upper:
            tooltip += f" | Transpuesto [{c:02d}, {r:02d}] = '{matrix_rows[c][r]}'"
        elif is_lower:
            tooltip += f" | Transpuesto [{c:02d}, {r:02d}] = '{matrix_rows[c][r]}'"
        if is_fixed:
            tooltip += f" | 🌟 PUNTO FIJO: {fixed_points[(r, c)]}"
        if is_blue:
            tooltip += " | Primo Azul (yellowblueprimes)"
        if is_yellow:
            tooltip += " | Primo Amarillo (yellowblueprimes)"

        style_str = " ".join(style)
        html_table.append(f'          <td style="{style_str}" title="{tooltip}">{ch}{badge}</td>')

    html_table.append('        </tr>')

html_table.append('      </tbody>')
html_table.append('    </table>')
html_table.append('  </div>')

# Leyenda y Análisis Estructural
html_table.append('  <!-- Leyenda y Métricas del Tablero -->')
html_table.append('  <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(280px, 1fr));gap:12px;margin-top:16px;">')

# Tarjeta 1: Estructura de las 3 Regiones
html_table.append('    <div style="background:rgba(15,23,42,0.6);border:1px solid #334155;padding:12px 14px;border-radius:6px;">')
html_table.append('      <h4 style="color:#fbbf24;margin:0 0 6px 0;font-size:12px;display:flex;align-items:center;gap:6px;">')
html_table.append('        <span>🟡</span> <b>Partición Geométrica Exacta (196 Celdas)</b>')
html_table.append('      </h4>')
html_table.append('      <ul style="margin:0;padding-left:16px;font-size:11.5px;color:#cbd5e1;line-height:1.5;">')
html_table.append('        <li><b style="color:#6ee7b7;">Triángulo Superior (91 celdas):</b> Mensaje en texto claro $M_{91}$ (Half): <code>INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE</code>.</li>')
html_table.append('        <li><b style="color:#fbbf24;">Diagonal Principal (14 celdas):</b> Clave canónica VIC de separación <code>FUBCDORA.LETHI</code>.</li>')
html_table.append('        <li><b style="color:#7dd3fc;">Triángulo Inferior (91 celdas):</b> Cadena SalPhaseIon <code>dbbi</code> leída en orden columna por columna ($c=0..12, r=c+1..13$).</li>')
html_table.append('        <li><b>Suma:</b> $91 + 14 + 91 = 196 = 14 \times 14$ celdas completas.</li>')
html_table.append('      </ul>')
html_table.append('    </div>')

# Tarjeta 2: Los 7 Puntos Fijos de Identidad
html_table.append('    <div style="background:rgba(15,23,42,0.6);border:1px solid #334155;padding:12px 14px;border-radius:6px;">')
html_table.append('      <h4 style="color:#f43f5e;margin:0 0 6px 0;font-size:12px;display:flex;align-items:center;gap:6px;">')
html_table.append('        <span>🔴</span> <b>Los 7 Puntos Fijos de Identidad ($M_{91}[r,c] = dbbi[c,r]$)</b>')
html_table.append('      </h4>')
html_table.append('      <ul style="margin:0;padding-left:16px;font-size:11.5px;color:#cbd5e1;line-height:1.5;">')
html_table.append('        <li><b>Fila 4 (Dedicatoria Hal Finney):</b> <code>(4, 7) = &apos;H&apos;</code>, <code>(4, 10) = &apos;F&apos;</code>, <code>(4, 13) = &apos;D&apos;</code> &rarr; <b>H, F, D</b> (Hal Finney Dedication).</li>')
html_table.append('        <li><b>Columna 13 (Fondo de Vida):</b> <code>(2, 13) = &apos;E&apos;</code>, <code>(4, 13) = &apos;D&apos;</code>, <code>(8, 13) = &apos;F&apos;</code>, <code>(12, 13) = &apos;E&apos;</code> &rarr; anagrama <b>FEED</b> (<i>"need funds to live"</i>).</li>')
html_table.append('        <li><b>Fila 5 (BetterHalf):</b> <code>(5, 6) = &apos;B&apos;</code> (inicio de <i>BETTERHALF</i>).</li>')
html_table.append('        <li><b>★ Ancla #FEFEFE:</b> La celda <code>(4, 7) = &apos;H&apos;</code> es la reflexión transpuesta exacta de <code>(7, 4) = &apos;h&apos;</code> (el ancla #FEFEFE bajo la pata del conejo de Fase 0).</li>')
html_table.append('      </ul>')
html_table.append('    </div>')

# Tarjeta 3: Los 24 Primos Divididos 12 / 12
html_table.append('    <div style="background:rgba(15,23,42,0.6);border:1px solid #334155;padding:12px 14px;border-radius:6px;">')
html_table.append('      <h4 style="color:#38bdf8;margin:0 0 6px 0;font-size:12px;display:flex;align-items:center;gap:6px;">')
html_table.append('        <span>🔵</span> <b>Bipartición Simétrica de los 24 Primos (&pi;(91) = 24)</b>')
html_table.append('      </h4>')
html_table.append('      <ul style="margin:0;padding-left:16px;font-size:11.5px;color:#cbd5e1;line-height:1.5;">')
html_table.append('        <li><b>12 Primos en Triángulo Superior ($M_{91}$):</b> 6 Azules (<code>SGKPKF</code>) + 6 Amarillas (<code>ALBEDS</code> &rarr; anagrama <b>BLADES</b>).</li>')
html_table.append('        <li><b>12 Primos en Triángulo Inferior (<code>dbbi</code>):</b> 9 Azules + 3 Amarillas.</li>')
html_table.append('        <li><b>0 Primos en Diagonal:</b> Ningún primo cae en la diagonal VIC. La partición es estrictamente $12 + 0 + 12 = 24$.</li>')
html_table.append('        <li><b>Ley de las Dos Mitades:</b> Cada primo superior tiene un reflejo directo en el triángulo inferior, demostrando el acoplamiento dual.</li>')
html_table.append('      </ul>')
html_table.append('    </div>')

html_table.append('  </div>')
html_table.append('</div>')

injected_html = "\n".join(html_table)
print(f"Generated HTML length: {len(injected_html)}")

# Leer MAPA_GSMG.html
with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Buscar punto de inserción: justo después de <div class="law" id="hal-fran-finney-dedicatoria"> y su tabla,
# o reemplazando el pequeño resumen de <h4 style="color:#93c5fd;margin:0 0 6px 0;font-size:12.5px;">📍 Proyección de la Dedicatoria en el Tablero Unificado 14 &times; 14:</h4>
target_str = '<div style="background:rgba(15,23,42,0.6);border:1px solid #334155;padding:12px;border-radius:6px;margin-top:10px;">\n        <h4 style="color:#93c5fd;margin:0 0 6px 0;font-size:12.5px;">📍 Proyecci&oacute;n de la Dedicatoria en el Tablero Unificado 14 &times; 14:</h4>'

if target_str in content:
    print("Found exact target string for replacement!")
    # Reemplazamos ese bloque o insertamos el tablero unificado completo justo antes
    new_content = content.replace(target_str, injected_html + "\n\n        " + target_str)
    with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Injected successfully into MAPA_GSMG.html!")
else:
    # Si hay ligeras diferencias en whitespace, buscar por subcadena
    idx = content.find('📍 Proyecci&oacute;n de la Dedicatoria en el Tablero Unificado 14 &times; 14:')
    if idx != -1:
        print(f"Found subtitle at {idx}, locating parent div...")
        parent_start = content.rfind('<div style="background:rgba(15,23,42,0.6);', 0, idx)
        new_content = content[:parent_start] + injected_html + "\n\n        " + content[parent_start:]
        with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Injected successfully by parent div search!")
    else:
        print("Could not find target substring!")
        sys.exit(1)
