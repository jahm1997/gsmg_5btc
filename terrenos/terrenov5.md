# Terreno v5 · Auditoría Unificada: Unión de Trozos, Reordenamiento Guiado y Regla "Zeroed Out"

**Fecha:** 2026-11-13  
**Objetivo:** Aplicar el Nulo Estadístico y el escepticismo científico para evaluar las tres hipótesis directas del diseño del autor:
1. Unión de los Trozos `0 + 1 + 2 + 3 + 4` de la Sopa en `salph_inner`, `ct_cosmic` y `ct_p32_trailing`.
2. Reordenamiento de `faed` guiado por `dbbi` y por las sumas de bloques, midiendo $I_1$ e $I_2$ (en 483 tokens `a,b` y 436 tokens `g,i`).
3. Regla *"Zeroed Out"* guiada por los 104 bits de `abba1` y las posiciones primas ($\pi(570) = 104$ y $\pi(91) = 24$).

---

## 1. Unión de los Dos Mundos (Trozos 0+1+2+3+4 de la Sopa)

Se probaron **648 combinaciones** (**7.776 intentos** en `salph_inner`, `ct_cosmic` y `ct_p32_trailing` con KDF `MD5` y `SHA256`, directo y `hex(sha256)`) concatenando en orden los valores resueltos de los 5 trozos separados por `'z'`:

- **Trozo 0 (`YBP + MSL`):** `479484` / `yellowblueprimes` / `""` + `6108766549978798108108736759668` / `matrixsumlist`
- **Trozo 1 (`LW`):** `ciaobellao` / `lastwordsbeforearchichoice`
- **Trozo 2 (`CFOB`):** `thispassword` / `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32` / `HASHTHETEXT`
- **Trozo 3 y 4 (`ENTER + ANS`):** `enter` / `\n` / `""` + `anstoo` / `ciaobellao` / `""`

Se evaluó tanto la concatenación directa como el modo `shabef` (hasheando cada pieza antes de concatenar).  
**Resultado:** `0 Hits`.

---

## 2. Reordenamiento de `faed` Guiado por `dbbi` y Sumas de Bloques ($I_1$ e $I_2$)

Se evaluó si ordenar las filas de `faed` por los valores numéricos de `dbbi` o por las sumas de los bloques hacía emerger estructura de digramas ($I_2$):

| Disposición | $I_1$ (Monogramas) | $I_2$ (Digramas) |
| :--- | :---: | :---: |
| `faed` (483 tokens `a,b`) — $69 \times 7$ ord. por `dbbi` (filas) | `0.10446` | `0.01088` |
| `faed` (483 tokens `a,b`) — $69 \times 7$ ord. por `dbbi` (cols) | `0.10446` | `0.01146` |
| `faed` (483 tokens `a,b`) — $21 \times 23$ ord. por suma (filas) | `0.10446` | `0.01157` |
| `faed` (483 tokens `a,b`) — $21 \times 23$ ord. por suma (cols) | `0.10446` | `0.01116` |
| `faed` (436 tokens `g,i`) — directo | `0.07429` | `0.00568` |
| `faed` (436 tokens `g,i`) — $4 \times 109$ por cols | `0.07429` | `0.00592` |
| `faed` (436 tokens `g,i`) — $109 \times 4$ por cols | `0.07429` | `0.00574` |

**Conclusión:** En todos los casos $I_2 \approx I_1^2$ ($0.10446^2 \approx 0.01091$ y $0.07429^2 \approx 0.00552$). Ningún reordenamiento por claves de `dbbi` o sumas genera digramas estructurados en texto natural bajo estos tokenizadores.

---

## 3. Regla "Zeroed Out" con `abba1` (104 bits) y Posiciones Primas

Se verificaron las dimensiones exactas:
- Apariciones de `'g'` en `faed`: **107**
- Posiciones primas en `faed` ($\pi(570)$): **104** (longitud exacta de `abba1`)
- Posiciones primas en `dbbi` ($\pi(91)$): **24** (número exacto de celdas coloreadas en Génesis)

Se evaluaron las máscaras poniendo a `'0'` las posiciones seleccionadas:
1. Primeras 104 y últimas 104 `'g'` de `faed` enmascaradas por `abba1` y `abba1_inv`.
2. Todas las 104 posiciones primas de `faed` (base-0 y base-1), y solo `'g'`/`'i'` en posiciones primas.
3. Posiciones `'b'`/`'e'` de `dbbi` enmascaradas por `abba1[0:91]`, `abba1_inv[0:91]` y por los 24 primos de `dbbi`.

Para cada cadena resultante se probó:
- Conversión directa `BigInt -> bytes` (umbral $>70\%$ ASCII imprimible).
- Agrupamiento en pares de 2 dígitos decimales (ASCII 32..99, umbral $>85\%$).
- Agrupamiento en ternas de 3 dígitos decimales (ASCII 032..126, umbral $>75\%$).

**Resultado:** Ninguna de las máscaras directas superó el umbral de legibilidad ASCII ni produjo una cadena hexadecimal/textual limpia.

---

## 4. Corrección del Hash Real de SalPhaseIon (`...0152f6a32`) en la Unión de Trozos

Se verificó el hash SHA-256 real de la URL de SalPhaseIon (`GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`):
- **Hash real:** `89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32`

Se ejecutó la prueba de unión de trozos `0+1+2+3+4` en `salph_inner`, `ct_cosmic` y `ct_p32_trailing` (**432 combinaciones = 5.184 intentos** con `89727c59...0152f6a32` y `gsmg.io/89727c59...0152f6a32`).  
**Resultado:** `0 Hits`.

---

## 5. Auditoría de los Segmentos de `dbbi` bajo Escapes `(b, e)` en el Tablero VIC

### A. Verificación de los índices reales en `sopa_salphaseion_cruda.txt`
Al cortar `dbbi` real (`dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe`) por las 5 `'x'` en `[27, 36, 56, 69, 78]`:
- **Seg 2 `[28:36]`:** `gebebbge` (termina en `'e'`, escape abierto que en el flujo continuo se une con `dbbi[36]='h'` $\to$ `'eh'`).
- **Seg 3 `[37:56]`:** `hebhhfbabfdhbeffcdb` (termina en `'b'`, escape abierto que en el flujo continuo se une con `dbbi[56]='b'` $\to$ `'bb'`).
- **Seg 4 `[57:69]`:** `fcccgbfbeegg` (cierra limpio).
- **Seg 5 `[70:78]`:** `cbedcibf` (sin `desk` `[71:75]`: `cibf`, cierra limpio).
- **Seg 6 `[79:91]`:** `ffgigbeeeabe` (cierra limpio).

*(Nota: al tomar `bbgehheb` en `[28:36]` había un desplazamiento de 4 posiciones respecto al índice 28 real, donde está `gebebbge`).*

### B. Barrido exhaustivo de las 80.640 asignaciones VIC (`{b=1, e=4}` y `{b=4, e=1}`)
Se recorrieron las 80.640 permutaciones posibles de las 7 letras restantes `{a, c, d, f, g, h, i}` sobre `{0, 2, 3, 5, 6, 7, 8, 9}` en el tablero oficial `FUBCDORA.LETHINGKYMVPS.JQZXW`, evaluando:
1. `dbbi[28:]` continuo (44 tokens)
2. `s_no_x` sin las `'x'` en 36, 56, 69, 78 (42 tokens)
3. `s_no_x_desk` sin `'x'` ni `desk` (39 tokens)

**Resultado:** Ninguna de las 80.640 asignaciones produce texto en inglés coherente (los mejores puntajes de bigramas son secuencias como `OHHZTHBBFJMABVFFUAMUUUOMVGOURMFFOROVLCV` y `CHHJYHAAFSMRAVFFORMOOOCMVICOVROUMFFCUCVLBV`).
