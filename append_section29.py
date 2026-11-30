import os

doc_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
content = """

---

## 29. EXPERIMENTO 173: VIC STRADDLING CHECKERBOARD HUMANO SOBRE DBBI Y FAED (Fase 3.2 exacto)

### 29.1 Hipótesis del Usuario (Pensamiento Humano)
- En la Fase 3.2, la cadena de 149 dígitos numéricos decodificó exactamente a:
  `INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE` (91 caracteres).
- `dbbi` tiene **exactamente 91 caracteres** y usa únicamente las letras `a..i` (dígitos 1 al 9, ¡sin el 0!).
- `faed` tiene 570 caracteres y también usa únicamente las letras `a..i`.
- En Fase 3.2 el autor usó un VIC straddling checkerboard con straddles 1 y 4 y el alfabeto:
  `FUBCDORA.LETHINGKYMVPS.JQZXW`
- Un diseñador humano que reutiliza su infraestructura usaría ese mismo tablero VIC para decodificar `dbbi` y `faed`.

### 29.2 Variantes Evaluadas
1. **Mapeo directo $a..i \\to 1..9$ con straddles (1, 4):**
   - $a=1, d=4$.
   - `dbbi` decodifica a 83 caracteres:
     `PUAUDURBBUCOUARECUCARUCOOCOCUCUUOCRRCURRDUEDXUCDDBPUDBBBOUDUCCOOCBUCSAUDUDDOAOUCCCEC`
   - Problema lingüístico: Hiperconcentración masiva de 'U', 'C', 'O', 'R' (debido a que $b=2 \\to U$, $e=5 \\to C$).
2. **Mapeo $a..i \\to 0..8$ con straddles (1, 4):**
   - En este mapeo, $b=1$ y $e=4$.
   - **Hallazgo estadístico:** En `dbbi`, `b` aparece 25 veces y `e` aparece 18 veces ($43/91 = 47.3\\%$). En un VIC real, los straddlers absorben el $50\\%$ de los dígitos porque encabezan todos los dígrafos.
   - Con $b=1, e=4$, `dbbi` tokeniza en **exactamente 63 tokens** (idéntico a la longitud de `agda` / `lastwordsbeforearchichoice`):
     `BLRIGUUHDKOFHHROHDDQVVNZOVOOC.IBOHCCUBLCUUUDIHQDPHBURIICDRDH.FH` (0 errores/caracteres desconocidos).
3. **Barrido exhaustivo de straddles sobre `dbbi` y `faed`:**
   - Todas las 36 combinaciones de pares de straddles $(s_1, s_2)$ sobre dígitos 0..8 y 1..9.
   - Evaluado sobre los alfabetos `FUBCDORA.LETHINGKYMVPS.JQZXW` y la variante `ZJQWX.` de Naddiseo.
   - Total de combinaciones probadas contra los 3 oráculos (`salph_inner`, `p32_trailing`, `cosmic`) con KDF md5 y sha256: 288 candidatos $\\times$ 2 KDFs $\\times$ 4 formatos = **2,304 decodificaciones AES**.

### 29.3 Resultados Criptográficos
- **Hits de padding válidos:** 0.
- Varios falsos positivos de padding PKCS#7 con ratios imprimibles entre 0.33 y 0.44 (ruido aleatorio, sin palabras en inglés ni llaves WIF).
- Conclusión: El tablero VIC de Fase 3.2 con la sustitución directa de letras $a..i$ a dígitos no abre los oráculos de forma aislada.
"""

with open(doc_path, "a", encoding="utf-8") as f:
    f.write(content)

print("Section 29 appended successfully.")

