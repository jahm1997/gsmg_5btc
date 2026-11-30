# Terreno v6 · Verificación de Codificación Directa `0..25` con Prefijos (`b=+9, e=+18` en `dbbi` y `g/i` en `faed`)

**Fecha:** 2026-11-13  
**Objetivo:** Comprobar la hipótesis humana de codificación directa de las 26 letras (`0..25`) usando únicamente las 9 letras `a..i` (`0..8`) con dos prefijos (`+9` y `+18`, o `+7` y `+14`), sin tablas aleatorias ni malabares numéricos post-hoc.

---

## 1. Decodificación Directa `0..25` de `dbbi` (`b=+9, e=+18` y `e=+9, b=+18`)

Regla probada:
- Token simple $x \in \{a..i\}$: valor $= v(x) \in \{0..8\}$
- Prefijo 1 + $x$: valor $= +9 + v(x) \in \{9..17\}$
- Prefijo 2 + $x$: valor $= +18 + v(x) \in \{18..25\}$

### Resultados sobre `dbbi[28:]` (44 tokens), `dbbi[27:]` (44 tokens) y `dbbi[0:]` (63 tokens):

- **`dbbi[28:]` (`b=+9, e=+18`, `oob=0`):**
  - Directo: `GTTPZHTHHFJODHNFFCDKFCCCGONYGUNDCIOOFGIGNWAN`
  - `-M91` (inicio token): `celpvdvgduvipanafpajmjylzoilnnpskubkamvdviss`
  - `-M91` (fin token): `ccywpdbgduwvpacafpagmjylzdnvnqnskuklamvdulsj`
  - `-M91` (secuencial): `cechehadxblwcdcrswkwycrxgbkxcbuzlbodagvdupwp`

- **`dbbi[28:]` (`e=+9, b=+18`, `oob=0`):**
  - Directo: `GKKYQHKHHFSXDHWFFCDTFCCCGXWPGLWDCIXXFGIGWNAW`
  - `-M91` (inicio token): `cvcymdmgduerpawafpasmjylzxrcneyskuktamvdezsb`
  - `-M91` (fin token): `ctpfgdsgdufepalafpapmjylzmwmnhwskutuamvddcss`
  - `-M91` (secuencial): `cvtqvhrdxbufcdlrswkfycrxgktocsdzlbxmagvddgwy`

- **`dbbi[0:]` (`b=+9, e=+18`, `oob=0`):**
  - Directo: `DKIOQCCNGRHANNIHNGGYTTPZHTHHFJODHNFFCDKFCCCGONYGUNDCIOOFGIGNWAN`
  - `-M91` (inicio token): `vxiwsiqnglomlnyogonrelpvdvgduvipanafpajmjylzoilnnpskubkamvdviss`

*(Nota: `dbbi[0:]` bajo `b=+9, e=+18` no produce ningún valor fuera de `0..25`, pero ni la lectura directa ni las restas contra `M91` forman texto plano en inglés).*

---

## 2. Decodificación Directa `0..25` de `faed` (436 tokens con prefijos `g` e `i`)

Se evaluó la misma regla directa sobre los 436 tokens de `faed` (prefijos `g` e `i`):

| Regla | `oob` (fuera de `0..25`) | $I_2$ (Digram IC) | Muestra directa (`[:65]`) |
| :--- | :---: | :---: | :--- |
| `(g=+9, i=+18)` | 11 / 436 | `0.00652` | `FAEDPEEDFCBDABHHPCADCFEDDODKRJAEDPSFAECQPCDAZEHAHBAHYCEXKFNFJXABX` |
| `(i=+9, g=+18)` | 6 / 436 | `0.00601` | `FAEDYEEDFCBDABHHYCADCFEDDXDTASAEDYJFAECZYCDAQEHAHBAHPCEOTFWFSOABO` |
| `(g=+7, i=+14)` | 0 / 436 | `0.00625` | `FAEDNEEDFCBDABHHNCADCFEDDMDIPHAEDNOFAECONCDAVEHAHBAHUCETIFLFHTABT` |
| `(i=+7, g=+14)` | 0 / 436 | `0.00617` | `FAEDUEEDFCBDABHHUCADCFEDDTDPWOAEDUHFAECVUCDAOEHAHBAHNCEMPFSFOMABM` |
| `(g=+7, i=+16)` | 0 / 436 | `0.00618` | `FAEDNEEDFCBDABHHNCADCFEDDMDIPHAEDNQFAECONCDAXEHAHBAHWCEVIFLFHVABV` |

Las restas modulares contra `M91`, `THEMATRIXHASYOU` y `matrixsumlist` en todas estas variantes tampoco producen texto legible en inglés (`I2 ≈ 0.006` en todos los casos).

---

## 3. Auditoría del Hash Real de SalPhaseIon (`...0152f6a32`) y Gramática `shabef`

### A. Hallazgo del Hash Verdadero y su Preimagen Exacta
Al contrastar con `gsmg_repo/README.md` y `hashes_directos.py`, se verificó que:
- **Preimagen real del Día 1:** `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`
- **SHA-256 real (URL de SalPhaseIon):**
  `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`
- **Hashes oficiales verificados de las Fases:**
  - **Fase 1:** `5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75`
  - **Fase 2:** `eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf`
  - **Fase 3:** `1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5`
  - **Fase 3.2:** `250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c`

*(Nota: el hash terminado en `...648e` y la variante `89727c598b9aa1cf...` en algunos textos eran variantes corruptas; solo `...8b9cd1cf...0152f6a32` es el hash SHA-256 exacto de la preimagen del Día 1).*

### B. Prueba Quirúrgica de `shabef ourfirsthintisyourlastcommand + [sep] + shabef anstoo`
Se probaron **738 candidatos** (**4.428 intentos** sobre `salph_inner`, `ct_p32_trailing` y `ct_cosmic` con KDF `MD5` y `SHA256`), cruzando:
- `H1` = `89727c598b9cd1cf...0152f6a32` (como hex string, 32 bytes binarios y su preimagen `GSMGIO5BTCPUZZLECHALLENGE1GSMG...`)
- `H2` = `sha256(ans)` y `ans` directo para: `F1`, `F2`, `F3`, `F3.2`, `F_all`, `F_all_hashes`, `ciaobellao`, `ciao bella o`, `thispassword`, `M91`, `why`, `thematrixhasyou`, `479484`, `msl`, `anstoo`, `enter`, `HASHTHETEXT`, `theseedisplanted`, `1GSMG`, `url`
- Separadores: `""`, `"\n"`, `"\r\n"`, `"enter"`, `" "`
- Formas: `H1 + sep + H2`, `hex(sha256(H1 + sep + H2))`, `H1_bin + sep + H2_bin`, y `H1_bin XOR H2_bin`.

**Resultado:** `0 Hits`.

---

## 4. Inspección Visual de Imágenes Oficiales y Pruebas en MAYÚSCULAS (`GSMGIO5BTCPUZZLECHALLENGE...`)

### A. Texto visible en `puzzle.png` y `SalPhaselonCosmicDuality.png`
1. **`puzzle.png` (Día 1):**
   Debajo de la línea roja: `GSMG.IO 5 BTC PUZZLE CHALLENGE` y junto al QR: `1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`.  
   Al quitar el punto y espacios $\rightarrow$ `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (cuyo SHA-256 abre SalPhaseIon).
2. **`SalPhaselonCosmicDuality.png` (Página SalPhaseIon):**
   - URL: `gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`
   - Título 1: `SalPhaseIon` (seguido del textarea de la Sopa; `graphic_salphaseion.png` es un recorte de este textarea).
   - Título 2: `Cosmic Duality` (seguido del textarea de `ct_cosmic`).

### B. Pruebas con Preimagen Real + `ans` y Receta Cósmica en MAYÚSCULAS / TitleCase
Se probaron **760 combinaciones** (**9.120 intentos** en `salph_inner`, `ct_p32_trailing` y `ct_cosmic`, KDF `MD5` y `SHA256`, directo y `hex(sha256)`):
- `GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe` (y `89727c598b9cd1cf...0152f6a32`) + separadores (`""`, `"\n"`, `"\r\n"`, `"enter"`, `" "`) + textos de respuesta en `lower`, `UPPER` y `Capitalize` (`F1`, `F2`, `F3`, `F3.2`, `ciaobellao`, `thispassword`, `M91`, `why`, `thematrixhasyou`, `salphaseion`, `cosmicduality`, `yinyang`, `matrixsumlist`, `yellowblueprimes`, `lastwordsbeforearchichoice`, `479484`, `msl`, `anstoo`, `enter`, `theseedisplanted`).
- Receta Cósmica con variantes en MAYÚSCULAS y TitleCase (`YELLOWBLUEPRIMES`, `CIAOBELLAO`, `LASTWORDSBEFOREARCHICHOICE`, `YINYANG`, `COSMICDUALITY`, `THISPASSWORD`, `ENTER`, `WHY`, `THEMATRIXHASYOU`).

**Resultado:** `0 Hits`.


---

## 5. Auditoría del Tablero Génesis 14×14 (Índices Primos, Listas `yinyang` y Receta Cósmica)

Extracción ejecutada directamente sobre `puzzles/gsmg_5btc/gsmg_repo/puzzle.png` (`1048x1556`, muestreo por mediana de celda):
- **Distribución de celdas (196 totales):** `Counter({'W': 86, 'K': 86, 'B': 15, 'Y': 9})`
- **`matrixsumlist` verificado:** `6108766549978798108108736759668` (`True`)

### 5.1 Índices primos por color (Amarillo `Y` y Azul `B`) en la matriz 14×14

| Recorrido / Indexación | Amarillas (`Y`) | Suma `Y` | Azules (`B`) | Suma `B` |
| :--- | :--- | :---: | :--- | :---: |
| **Row-Major 0-based** | `[13]` | `13` | `[5]` | `5` |
| **Row-Major 1-based** | `[]` | `0` | `[17, 47, 163, 193]` | `420` |
| **Col-Major 0-based** | `[89]` | `89` | `[7, 29, 37, 41, 59]` | `173` |
| **Col-Major 1-based** | `[109, 131, 139]` | `379` | `[19, 71, 79, 101, 191]` | `461` |
| **Espiral 0-based** | `[71, 79, 151, 167, 191]` | `659` | `[7, 23, 31, 47, 103, 127]` | `338` |

### 5.2 Listas `yinyang` (estilo `matrixsumlist`: conteo por filas + columnas)

- **Negras (`K`):** `5876564378776778597535657667`
- **Blancas (`W`):** `7467768954666564646797774775`

### 5.3 Barrido contra el oráculo AES (Receta Cósmica)

- **Combinaciones probadas:** `168` combinaciones (`2016` intentos en total)
- **Candados probados:** `ct_cosmic.txt`, `ct_salphaseion.txt` y `ct_p32_trailing.txt` (KDF `MD5` y `SHA256`, en crudo y `hex(sha256)`)
- **Esquema de llave:** `[YBP] + 6108766549978798108108736759668 + [ciaobellao|CIAOBELLAO] + [K_msl+W_msl | W_msl+K_msl | 8686 | 8685 | 44353544 | yinyang | ""]`
- **Resultado:** `Hits: 0`
