=== FRENTE A: PREDICCIONES FALSABLES DE `dbbi` (7×13) Y `faed` (`g=107`) ===

--- A.1 `dbbi` (91 = 7×13) y `7×7` alineado (F5, F6 desplazados) ---
F0: dbbibfbhccbeg | pares=['db', 'bi', 'bf', 'bh', 'cc', 'be'] | single=g
F1: bihabebeihbeg | pares=['bi', 'ha', 'be', 'be', 'ih', 'be'] | single=g
F2: gegebebbgehhe | pares=['ge', 'ge', 'be', 'bb', 'ge', 'hh'] | single=e
F3: bhhfbabfdhbef | pares=['bh', 'hf', 'ba', 'bf', 'dh', 'be'] | single=f
F4: fcdbbfcccgbfb | pares=['fc', 'db', 'bf', 'cc', 'cg', 'bf'] | single=b
F5: eeggecbedcibf | pares=['ee', 'gg', 'ec', 'be', 'dc', 'ib'] | single=f
F6: bffgigbeeeabe | pares=['bf', 'fg', 'ig', 'be', 'ee', 'ab'] | single=e

Verificación checksum de `single` vs 12 dígitos de la fila (a=1..9 y a=0..8):
F0 single='g'(7/6): sum19%9=3, sum19%10=8, sum08%9=0, xor08=12, sum_pB9%9=0, sum_pB10%9=3
F1 single='g'(7/6): sum19%9=4, sum19%10=8, sum08%9=1, xor08=4, sum_pB9%9=0, sum_pB10%9=4
F2 single='e'(5/4): sum19%9=0, sum19%10=3, sum08%9=6, xor08=7, sum_pB9%9=6, sum_pB10%9=0
F3 single='f'(6/5): sum19%9=0, sum19%10=4, sum08%9=6, xor08=0, sum_pB9%9=1, sum_pB10%9=0
F4 single='b'(2/1): sum19%9=2, sum19%10=7, sum08%9=8, xor08=1, sum_pB9%9=3, sum_pB10%9=2
F5 single='e'(5/4): sum19%9=4, sum19%10=8, sum08%9=1, xor08=10, sum_pB9%9=0, sum_pB10%9=4
F6 single='b'(2/1): sum19%9=6, sum19%10=0, sum08%9=3, xor08=8, sum_pB9%9=4, sum_pB10%9=6

Total pares alineados: 42 | Pares únicos: 25 / 81 posibles
Top 10 pares: [('be', 7), ('bf', 5), ('ge', 4), ('db', 2), ('bi', 2), ('bh', 2), ('cc', 2), ('ha', 1), ('ih', 1), ('bb', 1)]
Valores Base-9 (0..80) únicos (25): [9, 10, 13, 14, 16, 17, 19, 20, 24, 26, 28, 34, 36, 39, 40, 42, 47, 50, 55, 58, 62, 63, 68, 70, 79]

--- A.2 `faed` (570): Distribución de huecos (gaps) entre `'g'` (107 ocurrencias) ---
Total 'g'=107 (p=0.1877) | Gaps=106 | Media obs=4.028 vs Geométrica esp=4.327 | Max gap=27
Gap | Obs | Esp(Geom) | Obs-Esp
  0 |  28 |     19.90 |   +8.10
  1 |  16 |     16.16 |   -0.16
  2 |  11 |     13.13 |   -2.13
  3 |  10 |     10.66 |   -0.66
  4 |   7 |      8.66 |   -1.66
  5 |   7 |      7.04 |   -0.04
  6 |   6 |      5.72 |   +0.28
  7 |   4 |      4.64 |   -0.64
  8 |   2 |      3.77 |   -1.77
  9 |   1 |      3.06 |   -2.06
 10 |   2 |      2.49 |   -0.49
 11 |   2 |      2.02 |   -0.02
 12 |   1 |      1.64 |   -0.64
>=13|   9 |      7.10 |   +1.90
Top 5 lags de autocorrelación del vector `'g'` (d=1..30): [(22, 0.102, 2.39), (1, 0.091, 2.16), (14, -0.083, -1.95), (7, 0.07, 1.65), (19, -0.069, -1.62)]

`faed` sin `'g'` (len=463): histograma = {'a': 54, 'b': 49, 'c': 52, 'd': 49, 'e': 69, 'f': 57, 'h': 58, 'i': 75}
Top 5 lags por `IC_pair` en `faed_no_g` (esperado 8 símbolos uniforme ~1/64=0.0156): [(173, 0.01771, 290), (141, 0.01751, 322), (185, 0.01748, 278), (191, 0.01734, 272), (124, 0.01732, 339)]

=== FRENTE B: RASTREO DE `gnomad`, `barrystyle` Y AUDITORÍA DE PNGs ===

--- Coincidencias para `gnomad` (6) ---
  - `hj_content_sowut-data.js` L1: window.SOWUT={"generated": "2026-09-22", "source": "Telegram group \"GSMG Puzzle Solvers\", handle @SoWut, ids from the chat export", "messages": [{"id": 65, "date": "2019-04-20...
  - `hj_docs_CREATOR-LOG.md` L471: | 60309 | 2026-03-04 | META | Looks at gnomad. 👀 _(↩ @theseedisplanted: we can't proceed further and i believe we have been wasted years to prove it. id)_ | 'Looks at gnomad' — ...
  - `hj_docs_WALKTHROUGH.md` L2759: > **gnomad:** you were right
  - `INSPECCION_TRAMOS_DBBI_FAED_Y_SINTESIS.md` L168: > **gnomad:** you were right
  - `RESTO_HJ_ATTEMPTS_103_Y_ARCHIVOS.md` L1321: #60309 (2026-03-04 01:27) [META] [] [reply_to #60308 None: we can't proceed further and i believe we have been wasted years to prove it. idk what are u expect from us but you ne...
  - `WALKTHROUGH_SECCIONES_4_A_9.md` L1358: > **gnomad:** you were right

--- Coincidencias para `barrystyle` (14) ---
  - `hj_content_attempts.js` L347: "author": "@barrystyle",
  - `hj_content_attempts.js` L355: "provenance": "The yellow-cell positions come from content/matrix.js (pixel-verified against puzzle.png); the reverse+NOT rule and the prime value are from @barrystyle's msgs #1...
  - `hj_content_sowut-data.js` L1: window.SOWUT={"generated": "2026-09-22", "source": "Telegram group \"GSMG Puzzle Solvers\", handle @SoWut, ids from the chat export", "messages": [{"id": 65, "date": "2019-04-20...
  - `hj_docs_CREATOR-LOG.md` L260: | 8311 | 2022-12-11 | CONFIRM | .... That is very specific _(↩ @barrystyle: )_ | To barrystyle's image of the Time-Life book 'Cosmic Duality': 'That is very specific'. | COS |
  - `hj_docs_CREATOR-LOG.md` L266: | 8328 | 2023-01-09 | CONFIRM | @barrystyle, provided a very specific hint already. | '@barrystyle provided a very specific hint already' — the Time-Life 'Cosmic Duality' book c...
  - `hj_docs_CREATOR-LOG.md` L281: | 8438 | 2023-02-02 | BANTER | I'm staying out of this one 😅 _(↩ @barrystyle: LOL I swear you euro types have something wrong with you)_ | Staying out of a squabble. |  |
  - `MAPA_GSMG_BACKUP_EXPLOTADO.html` L1580: solved you'll see <b>how scary specific</b> that is 😂"</i> (#8315) · <i>"barrystyle provided a very
  - `MAPA_GSMG_MODERNO.html` L1575: solved you'll see <b>how scary specific</b> that is 😂"</i> (#8315) · <i>"barrystyle provided a very
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L296: - **Responde a (`#8310` @barrystyle):**
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L298: - **Respuestas:** `#8320` @zeroxcolombo: It was inevitable | `#8441` @barrystyle: i now understand the significance of this | `#25967` @jazzy2b: also with yin yang could it be r...
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L299: - *Nota:* To barrystyle's image of the Time-Life book 'Cosmic Duality': 'That is very specific'.
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L307: - **Jrk (@SoWut):** @barrystyle, provided a very specific hint already.
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L309: - *Nota:* '@barrystyle provided a very specific hint already' — the Time-Life 'Cosmic Duality' book cover (#8310).
  - `SOWUT_ENDGAME_CONVERSACIONES_Y_FIX_Q82.md` L383: - **Responde a (`#8436` @barrystyle):** LOL I swear you euro types have something wrong with you

--- Coincidencias para `black_banking` (12) ---
  - `AUDITORIA_SALPH_INNER_2026-11-10.md` L122: - **¿Qué más había alrededor?** Ese HTML sí trae algo sin explotar: los 8 nombres de imagen —`black_banking - war`, `blue_ca`, `blue_dig_i`, `blue_lock_lo`, `red_crypto_gic`, `r...
  - `CODIGO_FUENTE_LA_PRIMERA_PIEZA.md` L26: <img src="/img/black_banking - war.png">
  - `CODIGO_FUENTE_LA_PRIMERA_PIEZA.md` L43: | `black_banking - war` | negro | **war** |
  - `DOSSIER_FASE32_Y_OBJETOS_INTEL.md` L614: <img src="/img/black_banking - war.png">
  - `hj_docs_WALKTHROUGH.md` L373: - On a wrong answer, the server keeps you on `theseedisplanted` (you can detect this because the page still references the image `img/black_banking`). On the **correct** answer,...
  - `hj_docs_WALKTHROUGH.md` L498: elif 'img/black_banking' not in resp.content:
  - `LAS_8_TARJETAS_ORIGINALES.md` L12: | `black_banking - war.png` | 78×70 | 996 | 47 |
  - `MAPA_GSMG_BACKUP_EXPLOTADO.html` L2669: ["Confirmado por el código fuente","Los nombres de archivo de <code>theseedisplanted.html</code> describen exactamente las mismas 8 imágenes: <code>black_banking-war.png</code>,...
  - `MAPA_GSMG_MODERNO.html` L2729: ["Confirmado por el código fuente","Los nombres de archivo de <code>theseedisplanted.html</code> describen exactamente las mismas 8 imágenes: <code>black_banking-war.png</code>,...
  - `theseedisplanted.html` L15: <img src="/img/black_banking - war.png">
  - `WALKTHROUGH_TRAMOS_F0_F1_F21_F3.md` L377: - On a wrong answer, the server keeps you on `theseedisplanted` (you can detect this because the page still references the image `img/black_banking`). On the **correct** answer,...
  - `WALKTHROUGH_TRAMOS_F0_F1_F21_F3.md` L502: elif 'img/black_banking' not in resp.content:

--- Auditoría forense de PNGs en `puzzles/gsmg_5btc/` ---
- `bunny_crop.png` (1,181 B): 100×110, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `bunny_zoomed.png` (1,997 B): 350×375, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `extracted_img_0.png` (654 B): 32×32, depth=8, color=2, chunks={'IHDR': 1, 'pHYs': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `extracted_img_1.png` (18,807 B): 88×88, depth=8, color=6, chunks={'IHDR': 1, 'pHYs': 1, 'IDAT': 3, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `extracted_img_10.png` (49,468 B): 144×144, depth=8, color=6, chunks={'IHDR': 1, 'pHYs': 1, 'IDAT': 7, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `extracted_img_11.png` (6,838 B): 64×64, depth=8, color=6, chunks={'IHDR': 1, 'pHYs': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `extracted_img_2.png` (4,682 B): 48×48, depth=8, color=6, chunks={'IHDR': 1, 'pHYs': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_12.png` (2,242,167 B): 1358×907, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 35, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_13.png` (1,735,627 B): 1358×679, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 27, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_3.png` (625,906 B): 1100×516, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 10, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_4.png` (403,408 B): 720×338, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 7, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_5.png` (447,888 B): 720×319, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 7, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_6.png` (104,315 B): 720×289, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 2, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_7.png` (314,296 B): 720×404, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 5, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_8.png` (380,845 B): 720×414, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 6, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `img_9.png` (71,332 B): 584×484, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 2, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `puzzle.png` (29,931 B): 1048×1556, depth=8, color=6, chunks={'IHDR': 1, 'sRGB': 1, 'gAMA': 1, 'pHYs': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `qr_extracted.png` (2,074 B): 234×231, depth=8, color=6, chunks={'IHDR': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]
- `rabbit_crop.png` (1,893 B): 185×147, depth=8, color=2, chunks={'IHDR': 1, 'IDAT': 1, 'IEND': 1}, trailing_after_IEND=0 B, text_meta=[]

=== FRENTE C: ANATOMÍA DE LA TUBERÍA 2019 EN `sopa_salphaseion_cruda.txt` ===
Longitud cruda (con espacios): 1075 | Compacta (sin espacios): 1075
Segmento P3[860:959] (len=99): `shabefourfirsthintisyourlastcommandU2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z`
  - P3[:6]    = `shabef`
  - P3[6:35]  = `ourfirsthintisyourlastcommand`
  - Bisagra f = `fourfirsthintisyourlastcommand` (`fourfirsthintisyourlastcommand`)
  - H1 (64B)  = `U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z`
Segmento abba2[959:999] (40B) = `abbaabababbabbbaabbbabaaabbaabababbbaaba` -> `enter`
Segmento P4[999:1075] (len=76): `QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJshabefanstoo`
  - H2 (64B)  = `QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ`
  - Cola (12B)= `shabefanstoo` (`shabefanstoo`)
Base64 `H1+H2` (128 chars) -> 96 bytes: header=`b'Salted__'`, salt=`3ab585348552415d`, ct_len=80 B
Coincidencia exacta H1+H2 == ct_salphaseion.txt: True