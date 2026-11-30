import sys

html_path = 'puzzles/gsmg_5btc/MAPA_GSMG.html'
with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Herramientas
pos_herramientas = 5711
pos_graph = 8020
herramientas_raw = html[pos_herramientas:pos_graph]
inner_herramientas = herramientas_raw[len('<div class="col">'):].rstrip()
if inner_herramientas.endswith('</div>'):
    inner_herramientas = inner_herramientas[:-6].strip()

# 2. Ideas
pos_ideas = 180293
pos_ideas_end = pos_ideas + len(html[pos_ideas:html.find('<div id="mb">')].split('</div>\n</div>\n\n\n\n\n')[0]) + 13
ideas_raw = html[pos_ideas:pos_ideas_end]
inner_ideas = ideas_raw[len('<div class="col">'):].rstrip()
if inner_ideas.endswith('</div>'):
    inner_ideas = inner_ideas[:-6].strip()

print(f"inner_herramientas len: {len(inner_herramientas)}")
print(f"inner_ideas len: {len(inner_ideas)}")

# Agregar los hallazgos de Exp 355 y Exp 356 dentro de inner_ideas al final
nuevo_experimento_html = """
<div class="note" id="exp355" style="border:1px solid #10b981;background:#061a14;margin-top:14px;">
<b style="color:#10b981;font-size:1.1em;">Exp 355 · Reparación Canónica de dbbi (bg ➔ gb) y Oráculo Multicapa</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Re-ejecución sin defectos de transcripción sobre la puerta {1, 4, 21}, zeroed out y primos básicos {2,3,5,7}.</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Se reparó el defecto histórico donde 17 scripts probaron <code>dbbi</code> con las posiciones 12-13 invertidas (<code>bg</code> en vez de <code>gb</code>). Se evaluó el número canónico real bajo la puerta {1, 4, 21}, supresión de primos {2,3,5,7} y oráculo calibrado multicapa.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #1e3a2b;color:#10b981;"><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>dbbi Canónico Real</td><td>Puerta {1, 4, 21}, zeroed out y supresión de primos</td><td>57 candidatos limpios evaluados</td></tr>
<tr><td>Candados AES (EVP sha256/md5)</td><td>salph_inner, p32_trailing, cosmic</td><td>984 operaciones AES (3 paddings estocásticos ~3 esperado por azar)</td></tr>
<tr><td>Clave Cruda 32B (-K)</td><td>Inyección directa sin KDF</td><td>0 aperturas reales de candados</td></tr>
<tr><td>Wallets Half y Lucy</td><td>Escalares SECP256k1 en WIF comprimido y no comprimido</td><td>0 colisiones on-chain</td></tr>
<tr><td>Controles Positivos</td><td>cfob ➔ "thispassword" (100%) y hash160 Wallets</td><td><b style="color:#10b981;">100% DETECTADOS Y VALIDADOS</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 355:</b> El defecto de transcripción de los 17 scripts queda reparado y auditado. Queda demostrado que dbbi canónico por sí solo, incluso con la puerta {1, 4, 21} o sustitución de primos por cero, no es directamente la clave privada ni abre los candados suelto.</p>
</div>

<div class="note" id="exp356" style="border:1px solid #38bdf8;background:#081b26;margin-top:14px;">
<b style="color:#38bdf8;font-size:1.1em;">Exp 356 · Movimiento P: tail_64 (dbbi[27:]), Inversión en Reversa y Prime Basics</b><br>
<span style="color:#94a3b8;font-size:0.9em;">2026-11-11 · Evaluación de la cola no consumida de 64 caracteres tras "VIC you won".</span>
<p style="margin:6px 0 4px;font-size:0.95em;">Los primeros 27 caracteres de dbbi fueron consumidos por la biyección (VIC + youwon). Se probó <code>tail_64</code> puro (64 caracteres a..i) como bloque independiente en directo y en <b>reversa</b> (<i>"return to the source codes"</i>), diseminación de 43 caracteres primos básicos {b,c,e,g} y supresión de 'c' (DEL 'c') para alinear a 63 caracteres igual que <code>agda</code>.</p>
<table style="width:100%;font-size:0.85em;margin-top:6px;border-collapse:collapse;">
<tr style="border-bottom:1px solid #1e354a;color:#38bdf8;"><th>Parámetro</th><th>Espacio Evaluado</th><th>Resultado Oráculo</th></tr>
<tr><td>tail_64 (64 chars)</td><td>Directo y Reversa en Base 10, Base 9 y 64 nibbles hex (32B)</td><td>52 variantes sistemáticas generadas</td></tr>
<tr><td>Prime Basics {2,3,5,7}</td><td>Diseminación de 43 primos y 21 no-primos; re-inserción</td><td>Evaluado en directo y reversa</td></tr>
<tr><td>Alineación 63 chars (DEL 'c')</td><td>Supresión de cada una de las 6 letras 'c' (igual que agda 63 chars)</td><td>Evaluado en directo y reversa</td></tr>
<tr><td>Operaciones AES y Wallets</td><td>EVP sha256/md5, clave cruda 32B y secp256k1</td><td>852 ops AES (10 paddings estocásticos), 0 hits en candados o wallets</td></tr>
<tr><td>Control Positivo Plantado</td><td>agda ➔ "lastwordsbeforearchichoice"</td><td><b style="color:#10b981;">100% VALIDADO</b></td></tr>
</table>
<p style="color:#94a3b8;font-size:0.85em;margin-top:8px;"><b>Conclusión Exp 356:</b> Queda medido y cerrado el espacio de tail_64 como bloque suelto o clave cruda. El hallazgo estructural paralelo revela que en la sopa dbbi precede a matrixsumlist (exactamente igual que yellowblueprimes precede a matrixsumlist en la receta), y que tanto dbbi como faed carecen por completo de la letra 'o' (cero), presente en agda (3) y cfob (7).</p>
</div>
"""

inner_ideas += nuevo_experimento_html

# 3. Reescribir el HTML:
# - Cambiar .wrap para que sea display:block o 1 sola columna 100% width
# - Agregar en el header dos botones enormes: [🛠️ HERRAMIENTAS USADAS] y [💡 IDEAS Y EXPERIMENTOS]
# - Quitar la columna herramientas y la columna ideas de .wrap
# - El contenido central #graph ocupa el 100% del ancho
# - Crear dos modales dedicados: #modal-herramientas y #modal-ideas con botones de cierre, overlay oscuro y scroll independiente
# - Asegurar que todas las tablas dentro de los modales tengan overflow-x: auto o max-width para que NUNCA se desborden ni exploten la pantalla

header_buttons_html = """
<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin:12px 0 18px;">
  <div style="flex:1 1 300px;">
    <h1 style="margin:0 0 4px;">Mapa del GSMG.io 5 BTC — grafo de ingredientes, fases y candados</h1>
    <div class="meta">jahm1997 · 2026-11-11 (Exp 356 · Arquitectura 100% Ancho) ·
      <span style="color:var(--ok)">■</span> resuelto ·
      <span style="color:var(--part)">■</span> parcial ·
      <span style="color:var(--open)">■</span> abierto ·
      <span style="color:var(--ing)">■</span> ingrediente ·
      <span style="color:var(--src)">■</span> fuente ·
      <span style="color:var(--ret)">■</span> retirado
    </div>
  </div>
  <div style="display:flex;gap:14px;align-items:center;">
    <button id="btn-herramientas" style="background:#1e293b;color:#38bdf8;border:2px solid #38bdf8;border-radius:10px;padding:12px 20px;font-size:14px;font-weight:700;cursor:pointer;display:flex;align-items:center;gap:8px;box-shadow:0 4px 14px rgba(56,189,248,0.25);transition:all 0.2s;">
      🛠️ HERRAMIENTAS USADAS
    </button>
    <button id="btn-ideas" style="background:#1e293b;color:#fbbf24;border:2px solid #fbbf24;border-radius:10px;padding:12px 20px;font-size:14px;font-weight:700;cursor:pointer;display:flex;align-items:center;gap:8px;box-shadow:0 4px 14px rgba(251,191,36,0.25);transition:all 0.2s;">
      💡 IDEAS Y EXPERIMENTOS (★)
    </button>
  </div>
</div>
"""

# Reemplazar el h1 y meta antiguos
pos_h1 = html.find('<h1>Mapa del GSMG.io 5 BTC')
pos_tip = html.find('<div class="tip">', pos_h1)
# El nuevo header entra reemplazando desde pos_h1 hasta pos_tip
head_section_old = html[pos_h1:pos_tip]

# Actualizar el estilo CSS de .wrap para que sea ancho completo
css_old = ".wrap{display:grid;grid-template-columns:270px minmax(0,1fr) 290px;gap:18px;align-items:start}"
css_new = """.wrap{display:block;width:100%;max-width:100%;position:relative}
.modal-full{position:fixed;inset:0;background:rgba(0,0,0,0.85);backdrop-filter:blur(5px);display:none;z-index:9999;padding:30px 20px;overflow-y:auto}
.modal-full.on{display:flex;justify-content:center;align-items:flex-start}
.modal-body{background:#0f172a;border:2px solid #334155;border-radius:14px;max-width:920px;width:100%;padding:28px;box-shadow:0 25px 60px rgba(0,0,0,0.7);position:relative;margin:20px 0}
.modal-close{position:absolute;top:16px;right:20px;font-size:28px;color:#94a3b8;cursor:pointer;line-height:1}
.modal-close:hover{color:#fff}
.modal-body table{width:100%;table-layout:auto;border-collapse:collapse;margin:10px 0}
.modal-body td, .modal-body th{word-break:break-word;padding:8px;border:1px solid #1e293b}
"""

html_mod = html.replace(css_old, css_new)
html_mod = html_mod.replace(head_section_old, header_buttons_html)

# Ahora remover la columna herramientas y la columna ideas de .wrap
# La parte central #graph comienza en pos_graph
# y termina antes de pos_ideas.
# Construyamos el nuevo .wrap con solo #graph adentro ocupando el 100% width
part_before_wrap = html_mod[:html_mod.find('<div class="wrap">') + len('<div class="wrap">')]
# El graph va desde <div class="col" id="graph"> hasta el final del contenido de graph
# Vamos a extraer graph exactamente
graph_start = html_mod.find('<div class="col" id="graph">')
# Modifiquemos graph para que no tenga límite de columna
graph_content = html_mod[graph_start:html_mod.find(ideas_raw[:30])]
# Limpiar el cierre de graph
# El graph_content termina cerrando su div
graph_content = graph_content.strip()

# Modales HTML
modales_html = f"""
<!-- MODAL HERRAMIENTAS USADAS -->
<div id="modal-herramientas" class="modal-full">
  <div class="modal-body" style="border-color:#38bdf8;">
    <span class="modal-close" onclick="closeModal('modal-herramientas')">×</span>
    <h2 style="color:#38bdf8;border-bottom:1px solid #1e293b;padding-bottom:10px;margin-top:0;">🛠️ HERRAMIENTAS USADAS EN EL PROYECTO</h2>
    <div style="font-size:13.5px;line-height:1.6;">
      {inner_herramientas}
    </div>
  </div>
</div>

<!-- MODAL IDEAS Y EXPERIMENTOS -->
<div id="modal-ideas" class="modal-full">
  <div class="modal-body" style="border-color:#fbbf24;">
    <span class="modal-close" onclick="closeModal('modal-ideas')">×</span>
    <h2 style="color:#fbbf24;border-bottom:1px solid #1e293b;padding-bottom:10px;margin-top:0;">💡 IDEAS Y EXPERIMENTOS (★ Son Tuyas)</h2>
    <div style="font-size:13.5px;line-height:1.6;">
      {inner_ideas}
    </div>
  </div>
</div>
"""

# JS para controlar los modales y redibujar SVG al abrir
js_modal_controls = """
function openModal(id) {
  document.getElementById(id).classList.add('on');
}
function closeModal(id) {
  document.getElementById(id).classList.remove('on');
}
document.getElementById('btn-herramientas').addEventListener('click', () => openModal('modal-herramientas'));
document.getElementById('btn-ideas').addEventListener('click', () => openModal('modal-ideas'));
window.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-full')) {
    e.target.classList.remove('on');
  }
});
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-full').forEach(m => m.classList.remove('on'));
  }
});
"""

# Ensamblaje completo
final_html = part_before_wrap + "\n" + graph_content + "\n</div>\n" + modales_html

# Insertar el JS antes de </script>
pos_last_script = html_mod.rfind('</script>')
script_part = html_mod[html_mod.find('<script>'):pos_last_script]
final_html += "\n" + html_mod[html_mod.find('<div id="mb">'):html_mod.find('<script>')] + "<script>\n" + script_part[len('<script>'):] + "\n" + js_modal_controls + "\n</script>\n</html>"

with open('puzzles/gsmg_5btc/MAPA_GSMG_MODERNO.html', 'w', encoding='utf-8') as f:
    f.write(final_html)

print("MAPA_GSMG_MODERNO.html generado con éxito!")

