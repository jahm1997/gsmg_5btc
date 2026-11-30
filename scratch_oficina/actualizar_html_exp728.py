# -*- coding: utf-8 -*-
import sys
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
HTML_PATH = BASE_DIR / "MAPA_GSMG.html"

content = HTML_PATH.read_text(encoding="utf-8", errors="ignore")

card_58_html = """              <tr>
                <td><b>58. <code>Ajedrez Tablero 14: Variante 1.3 T&eacute;rminos T&eacute;cnicos y Paradojas</code><br><code>Exp 728</code>: Evaluaci&oacute;n de 228 T&eacute;rminos de Ajedrez, Paradojas (Stalemate, Zugzwang, Desperado) y Dutch Terms</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_variante_1_3_terms.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de conceptos ajedrec&iacute;sticos y paradojas de teor&iacute;a de juegos inspirados en <i>"Raising the stakes without extra chances of winning"</i>, finales de tablas/ahogado (<code>stalemate</code>, <code>patstelling</code>, <code>zugzwang</code>, <code>zetdwang</code>, <code>underpromotion</code>, <code>remise</code>, <code>desperado</code>, <code>son of sorrow</code>) y frases normalizadas contra los 4 candados.<br>
                  &bull; <b>Resultado:</b> 5.472 operaciones AES evaluadas bajo or&aacute;culo de 4 criterios (incluyendo doble clave privada SECP256K1 de 32B crudos) arrojaron 0 hits. Se descartan los t&eacute;rminos t&eacute;cnicos y paradojas aisladas.
                </td>
                <td><b>5.472 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>228 T&eacute;rminos Evaluados<br>T&eacute;rminos T&eacute;cnicos: Descartados</td>
              </tr>
"""

target = '                <td><b>7.056 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>294 Posiciones FEN<br>FEN 2x14 Est&aacute;tico: Descartado</td>\n              </tr>'

if target in content:
    replacement = target + "\n" + card_58_html
    new_content = content.replace(target, replacement, 1)
    HTML_PATH.write_text(new_content, encoding="utf-8")
    print("[+] Card 58 insertada exitosamente en MAPA_GSMG.html")
else:
    print("[-] No se encontró el bloque target de Card 57 en MAPA_GSMG.html")
