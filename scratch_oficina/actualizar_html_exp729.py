# -*- coding: utf-8 -*-
import sys
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
HTML_PATH = BASE_DIR / "MAPA_GSMG.html"

content = HTML_PATH.read_text(encoding="utf-8", errors="ignore")

card_59_html = """              <tr>
                <td><b>59. <code>Ajedrez Tablero 14: Variante 1.4 Coordenadas Primas y Paradojas</code><br><code>Exp 729</code>: Evaluaci&oacute;n de Coordenadas Rey-Dama (Sad Board 2x14 y G&eacute;nesis 14x14) y Paradojas de Juegos/Bitcoin</b></td>
                <td>
                  &bull; <b>Script:</b> <code>test_variante_1_4_coordinates.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hip&oacute;tesis:</b> Evaluaci&oacute;n de que la contrase&ntilde;a fuera una notaci&oacute;n de coordenadas de casillas (<code>Kb2Qe5</code>, <code>b2e5</code>, <code>Kb2Qe1</code>, <code>K:b2,Q:e5</code>) restringidas a las columnas primas {2, 3, 5, 7, 11, 13} de <i>FUBCD</i> (Rey), <i>ORACLE</i> (Dama), <i>THINGKY</i> (Caballo) y <i>MVPS</i> (Pe&oacute;n) en el Sad Board 2x14 y la celda #FEFEFE de G&eacute;nesis (e7/g5), as&iacute; como conceptos de <i>"Raising the stakes without extra chances of winning"</i> (Paradoja de San Petersburgo, Martingala, Sunk Cost, Dificultad/Halving de Bitcoin).<br>
                  &bull; <b>Resultado:</b> 16.128 operaciones AES evaluadas bajo or&aacute;culo de 4 criterios (doble clave privada SECP256K1 de 32B crudos, ASCII y PKCS#7) arrojaron 0 hits. Se descartan las coordenadas y paradojas directas.
                </td>
                <td><b>16.128 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>672 Candidatos Evaluados<br>Coordenadas/Paradojas: Descartadas</td>
              </tr>
"""

target = '                <td><b>5.472 ops AES &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>228 T&eacute;rminos Evaluados<br>T&eacute;rminos T&eacute;cnicos: Descartados</td>\n              </tr>'

if target in content:
    replacement = target + "\n" + card_59_html
    new_content = content.replace(target, replacement, 1)
    HTML_PATH.write_text(new_content, encoding="utf-8")
    print("[+] Card 59 insertada exitosamente en MAPA_GSMG.html")
else:
    print("[-] No se encontró el bloque target de Card 58 en MAPA_GSMG.html")
