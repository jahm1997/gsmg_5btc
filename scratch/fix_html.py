# -*- coding: utf-8 -*-
import os

path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\MAPA_GSMG.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# Marker of Exp 732 start
marker = "62. <code>Aanstoot (Piedra de Tropiezo"
idx_732 = text.find(marker)
if idx_732 != -1:
    idx_tr = text.rfind("<tr>", 0, idx_732)
    prefix = text[:idx_tr]
    
    clean_tail = """              <tr>
                <td><b>60. <code>Psicolog&iacute;a Real del Autor (Jrk / @SoWut): Delta del Guion de The Matrix, Fase 0 LSBs (11110 / Theory of Everything) y Microstep de SalPhaseIon</code><br><code>Exp 730</code>: Verificaci&oacute;n Determinista Sin Fuerza Bruta de los Tokens del Autor, <code>dbbi</code> (91) y <code>faed</code> (570)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>scratch/exp730_psicologia_autor_verificacion.py</code> + Informe <code>HALLAZGO_PSICOLOGIA_DEL_AUTOR_JRK.md</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Hallazgo Documental:</b> Desmontados con citas primarias de Jrk los 3 mitos: (1) <code>HALF AND BETTERHALF</code> son Jrk y su esposa/pareja (<code>#3902</code> <i>"Well spotted"</i>, <code>#39241</code>, <code>#60324</code>); (2) <code>23 ciphers, 16 encryptions, 7 intertwined passwords</code> es la parodia literal de <i>"23 individuals, 16 female, 7 male"</i> del guion del Arquitecto en <i>The Matrix Reloaded</i>; (3) <code>fourty</code> es un typo confirmado por Jrk (<code>#5960</code>) del 140% de ROI del bot de GSMG.IO. Documentada adem&aacute;s la conexi&oacute;n de <code>unverified__11110.md</code> (los 24 LSBs Azul/Amarillo de Fase 0 <code>111101110011110110010010</code> = <code>0xf73d92</code> arrancan con <code>11110</code> = Parte 5 <i>Theory of Everything</i>: Jim Carrey [23], Jim Gates [Adinkras], <i>Simulacra and Simulation</i> y Zerg <b>Overlord</b> [30]).<br>
                  &bull; <b>Resultado Experimental:</b> Evaluadas determin&iacute;sticamente las palabras exactas modificadas/omitidas en el guion del Arquitecto, los 24 bits de Fase 0, las soluciones l&oacute;gicas de <i>Theory of Everything</i> y las extracciones primas/DEL sobre <code>dbbi</code> (91 chars, $\pi(91)=24$, y eliminaci&oacute;n de las 25 <code>'b'</code> $\to$ 66 chars) y <code>faed</code> (570 chars, $\pi(570)=104$) en el pipeline de <code>SalPhaseIon</code>: <b>0 hits directos de concatenaci&oacute;n plana</b>, quedando limpia la bit&aacute;cora de falsos mitos y acotado el problema exclusivamente al paso de decodificaci&oacute;n de <code>dbbi</code> (91) y <code>faed</code> (570).
                </td>
                <td><b>8.998 Candidatos Deterministas &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>3 Mitos Desmontados con Evidencia Primaria<br>Informe + Bit&aacute;cora: Actualizados</td>
              </tr>
              <tr>
                <td><b>61. <code>"It's In Front of Your Eyes" (#8446), Orden Pre-YinYang (#39237) y Teclado QWERTY / Pares Base-9</code><br><code>Exp 731</code>: Verificaci&oacute;n de Columnas QWERTY 1..9, Bloques de 2/3 D&iacute;gitos Base-9 y Recetas AES de 3 Ingredientes (Sin <code>yinyang</code>)</b></td>
                <td>
                  &bull; <b>Script:</b> <code>scratch/exp731_teclado_base9_y_pre_yinyang.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Evidencia Primaria (<code>#39237</code>, 2025-04-28):</b> En respuesta a <code>@silver_anth</code> (<i>"is yinyang found after decoding an AES ciphertext?"</i>), Jrk confirma: <b><i>"It's the next phase, but I await the day someone finally gets there."</i></b> Y el origen exacto de <i>"it's in front of your eyes"</i> es el token #6 del binario invertido <code>#8446</code> (2023-02-23), an&aacute;logo a <i>"hiding, nearly unprotected, in plain sight... where daughters hit magic keypads"</i> de Fase 2 (donde la pista <code>Q</code> us&oacute; las teclas num&eacute;ricas encima de <code>I</code> y <code>W</code> en el teclado QWERTY).<br>
                  &bull; <b>Resultado Experimental:</b> Evaluados 25.658 candidatos deterministas: (1) Mapeo de teclado QWERTY / Numpad <code>1..9</code> (<code>a..i</code>) por filas y pares <code>(columna, fila)</code> sobre <code>dbbi</code> (91) y <code>faed</code> (570); (2) Bloques fijos de 2 y 3 d&iacute;gitos en Base-9 (<code>0..80</code> y <code>0..728</code>) sobre los 285 pares y 190 ternas de <code>faed</code> y <code>dbbi</code>; y (3) Recetas AES de 3 ingredientes previas a la fase <code>yinyang</code> (<code>yellowblueprimes</code> &times; <code>matrixsumlist</code> &times; <code>lastwordsbeforearchichoice</code> + directivas de <code>salph_inner</code> y hash <code>#225</code> de la primera pista) contra los 3 candados del autor y <code>secp256k1</code>: <b>0 hits</b>.
                </td>
                <td><b>25.658 Candidatos Deterministas &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Orden Pre-YinYang (<code>#39237</code>): Documentado<br>Teclado 1..9 &amp; Pares Base-9: Descartados</td>
              </tr>
              <tr>
                <td><b>62. <code>Aanstoot (Piedra de Tropiezo / Salvaci&oacute;n), P2SH32 / Hash256 Bitcoin y Rebotes de 3er Orden</code><br><code>Exp 732</code>: Evaluaci&oacute;n de Neerland&eacute;s B&iacute;blico, Doble SHA-256 (Hash256), Desacople L1/L2 y Simetr&iacute;a de Terminal</b></td>
                <td>
                  &bull; <b>Script:</b> <code>scratch/exp732_aanstoot_p2sh32_y_rebotes.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Conexi&oacute;n Ling&uuml;&iacute;stica y Teol&oacute;gica:</b> En neerland&eacute;s, <i>"steen des aanstoots"</i> (la piedra de tropiezo de Isa&iacute;as 8:14 / Romanos 9:33 en la doctrina de la Salvaci&oacute;n / <i>SalPhaseIon</i>) conecta fon&eacute;ticamente con <code>anstoo</code> (<i>"ans too"</i> / <i>"aanstoot"</i> / <i>"ans to 0"</i>).<br>
                  &bull; <b>Criptograf&iacute;a Bitcoin (P2SH32 / Hash256):</b> La estructura sim&eacute;trica <code>shabef</code> ... <code>enter</code> ... <code>shabef anstoo</code> modela la funci&oacute;n can&oacute;nica <code>Hash256</code> de Bitcoin (Doble SHA-256: <code>sha256(sha256(x))</code>) y los bloques de 80 bytes (an&aacute;logos al umbral de colisi&oacute;n de 80 bits en P2SH tradicional).<br>
                  &bull; <b>Resultado Experimental:</b> Evaluados 8.697 candidatos derivados &uacute;nicos sobre los 5 or&aacute;culos aut&eacute;nticos (<code>salph_full</code> 80B, <code>salph_line1</code> 32B, <code>salph_line2</code> 48B, <code>p32_trailing</code> 80B y <code>cosmic</code> 1328B) con KDF dual MD5 y SHA-256: <b>0 hits reales</b>.
                </td>
                <td><b>8.697 Candidatos Derivados &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>Desacople L1/L2: Auditado<br>Neerland&eacute;s &amp; Doble SHA: Verificado</td>
              </tr>
              <tr>
                <td><b>63. <code>Verificaci&oacute;n Integral de las 15 Opciones Estrat&eacute;gicas (Cuadrantes I a IV)</code><br><code>Exp 733</code>: Evaluaci&oacute;n de los 4 Cuadrantes: Aanstoot/Sion, Terminal Hash256, VIC faed/dbbi T13 y Cosmic p&aacute;g. 10</b></td>
                <td>
                  &bull; <b>Script:</b> <code>scratch/exp733_verificacion_integral_15_opciones.py</code> (Controles Fase 2 y Fase 3.2: <b>PASS 100%</b>).<br>
                  &bull; <b>Alcance de los 4 Cuadrantes (15 Opciones):</b><br>
                  1. <i>Cuadrante I (Neerland&eacute;s Teol&oacute;gico):</i> <code>aanstoot</code>, <code>steendesaanstoots</code> (Romanos 9:33 en Sion / <i>SalPhaseIon</i>), <code>dehoeksteen</code> (Salmo 118:22), <code>geestverruimend</code>, <code>wederhelft</code>.<br>
                  2. <i>Cuadrante II (Terminal Interactiva &amp; Bitcoin Hash256):</i> Comandos Fase 0/1 (<code>theseedisplanted</code>, hash #225, <code>hashthetext</code>) + <code>enter</code> + respuestas, Doble SHA-256 (<code>Hash256</code> de Bitcoin) y comandos OpenSSL de Fase 3.2.<br>
                  3. <i>Cuadrante III (Estructura VIC faed &amp; Tri&aacute;ngulo T13=91 dbbi):</i> Tokens VIC de <code>faed</code>, cola terminal de 32 chars ($4.6\\sigma$), colores y firma 1-888-666-91 de <code>dbbi</code>.<br>
                  4. <i>Cuadrante IV (Desbloqueo de YinYang #39237, Half/Better Half &amp; The Unity of Opposites):</i> Recetas de 3 ingredientes pre-YinYang, nombres/direcciones de la pareja y citas textuales de la p&aacute;gina 10 de <i>Cosmic Duality</i>.<br>
                  &bull; <b>Resultado Experimental:</b> 587 semillas &uacute;nicas y 5.191 contrase&ntilde;as derivadas evaluadas contra los 5 or&aacute;culos aut&eacute;nticos (<code>salph_full</code>, <code>salph_line1</code>, <code>salph_line2</code>, <code>p32_trailing</code>, <code>cosmic</code>) con KDF dual SHA-256 y MD5 (51.910 descifrados AES): <b>0 hits directos con $\\ge 70\\%$ ASCII o WIF</b>.
                </td>
                <td><b>5.191 Contrase&ntilde;as Derivadas (51.910 AES evals) &rarr; 0 hits</b><br>Controles: <b>PASS 2/2</b><br>15 Opciones Estrat&eacute;gicas: Verificadas<br>Aanstoot, Hash256, VIC &amp; Cosmic p10: Documentados</td>
              </tr>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body>
</html>"""
    
    with open(path, "w", encoding="utf-8") as f:
        f.write(prefix + clean_tail)
    print("SUCCESS_CLEANED_ALL_4")
else:
    print("MARKER NOT FOUND")
