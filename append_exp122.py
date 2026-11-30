exp_text = """
---

## 122. EXPERIMENTO 122: ASALTO HUMANO CANÓNICO DE LA CADENA HISTÓRICA SOBRE SALPH_INNER Y P32_TRAILING (98,616 DESCIFRADOS)

### 122.1 Hipótesis y Fundamento Humano
- **Diseño Humano y Autocontenido ("No internet needed"):**
  A lo largo de toda la historia del puzzle GSMG, cada fase se ha desbloqueado utilizando las respuestas de las etapas anteriores combinadas y pasadas por `sha256`:
  1. Fase 2 se abrió con la concatenación de las 7 pistas (`causality`, `Safenet`, `Luna`, `HSM`, `11110`, código fuente `main.cpp`, jugada budista).
  2. Fase 3.2 se abrió con la concatenación de las 3 pistas (`jacquefresco`, `giveitjustonesecond`, `heisenbergsuncertaintyprinciple`).
  3. SalPhaseIon se abrió con el hash de la primera pieza del puzzle (`89727c598b9cd1...`).
- **El Marco de SalPhaseIon:**
  El candado central `salph_inner` está delimitado en claro por:
  $$\\mathbf{shabef}\\;\\text{our first hint is your last command}\\;[\\text{BLOB}]\\,\\text{enter}\\,[\\text{BLOB}]\\;\\mathbf{shabef}\\;\\text{anstoo}$$
  donde `shabef` es la transliteración estricta de `sha256` ($b=2, e=5, f=6$).
- **Variables Evaluadas:**
  - `our first hint`:
    - Mensaje #225 de Telegram (primer hint público del creador): `5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75` y su preimagen `theflowerblossomsthroughwhatseemstobeaconcretesurface`.
    - URL inicial: `theseedisplanted` / `the seed is planted`.
    - Imagen Génesis: `follow the white rabbit` / `followthewhiterabbit` / `GSMG MEGANIGMA`.
    - Poema 2020: `Roses are White but often Red...`.
  - `your last command`:
    - `HASHTHETEXT` / `hashthetext` (orden de Decentraland).
    - Hash Génesis: `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` y su preimagen `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`.
    - Contraseña de Fase 3.2: `250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c`.
    - Llave Beaufort: `THEMATRIXHASYOU`.
    - Mandatos del Arquitecto: `return to the source codes`, `reinserting the prime basics`.
  - `anstoo`:
    - Frase VIC de Fase 3.2: `IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE`.
    - Sub-frases: `HALF AND BETTER HALF`, `BETTER HALF`, `Lucy`, `17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa`.
    - Saludo del Arquitecto: `ciao bella o`, `ciaobellao`, `the one`.
    - Directrices VIC de `faed`: `POINT TO YIN`, `WRITTEN, NOT HURRYING`, `KNOW HINT`, `FOUR THEM`.
  - Combinaciones estructurales con `thispassword` y el separador `enter` (`\\n`, `\\r\\n`).
  - Auditoría Base64 de `salph_inner`: variante original `E1BMl5HI8` (con `l`), variante `E1BMI5HI8` (con `I`) y variante `E1BM15HI8` (con `1`).
  - 4 modos criptográficos: texto directo (`raw`), SHA-256 hexadecimal (`sha256_hex`), digest binario de SHA-256 (`sha256_raw`) y doble hash (`double_hex`), bajo KDFs OpenSSL `sha256` y `md5`.

### 122.2 Ejecución y Resultados
- Script: [`experimento_122_movida1_asalto_humano_salph.py`](experimento_122_movida1_asalto_humano_salph.py).
- Contraseñas base evaluadas: 4,109 combinaciones.
- Operaciones de descifrado AES ejecutadas: **98,616 pruebas**.
- **Resultado:** **0 hits legibles (ratio $\\ge 0.65$).**
- **Conclusión Técnica:**
  Las concatenaciones sintácticas superficiales de los nombres y frases históricas directas no abren `salph_inner` ni `p32_trailing`. La frase *"our first hint is your last command"* y *"anstoo"* no operan como una simple lista concatenada de strings en claro, sino que requieren el operador geométrico/aritmético dictado por `faed` (`POINT TO YIN`) y el tablero de Génesis.
"""

for p in ["puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md", "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"]:
    with open(p, "a", encoding="utf-8") as f:
        f.write(exp_text)
    print("Appended Exp 122 to", p)

