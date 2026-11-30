#!/usr/bin/env python3
from pathlib import Path

html_path = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html")
html = html_path.read_text(encoding="utf-8")

target = """<td><b>7.056 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>294 Posiciones FEN<br>FEN 2x14 Est&aacute;tico: Descartado</td>
              </tr>"""

new_row = """<td><b>7.056 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>294 Posiciones FEN<br>FEN 2x14 Est&aacute;tico: Descartado</td>
              </tr>
              <tr>
                <td><b>58. <code>Ajedrez Tablero 14: Variante 1.3 Términos Técnicos y Paradojas</code><br><code>Exp 728</code>: Evaluación de 228 Conceptos Técnicos de Ajedrez y Teoría de Juegos</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_variante_1_3_terms.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hipótesis:</b> Evaluación de que la clave de <code>ct_p32_trailing</code> fuera el nombre del concepto o regla de ajedrez/juegos para "Raising the stakes without extra chances of winning" en inglés y holandés (<code>stalemate</code>, <code>zugzwang</code>, <code>underpromotion</code>, <code>desperado</code>, <code>benoni</code>, <code>patstelling</code>, <code>zetdwang</code>, <code>armageddon</code>).<br>
                  &bull; <b>Resultado:</b> 5.472 operaciones AES evaluadas bajo oráculo de doble clave privada <code>secp256k1</code> (HALF y LUCY) arrojaron 0 hits. Se descartan los términos técnicos aislados.
                </td>
                <td><b>5.472 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>228 Términos Técnicos<br>Términos Técnicos: Descartados</td>
              </tr>"""

if target in html:
    html = html.replace(target, new_row)
    html_path.write_text(html, encoding="utf-8")
    print("[OK] MAPA_GSMG.html actualizado con la tarjeta 58 (Exp 728).")
else:
    print("[ERROR] No se encontro target en MAPA_GSMG.html")
