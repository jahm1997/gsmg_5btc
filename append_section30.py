doc_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"

content = """

---

## 30. EXPERIMENTO 174: LAS 4 HIPÓTESIS CONCEPTUALES DE LA DUALIDAD PARA SALPH_INNER

### 30.1 Planteamiento
Con base en la evidencia de que `salph_inner` (80 B) contiene el texto plano de 64 bytes que define `yinyang`, se ejecutó una batería de pruebas de las 4 hipótesis conceptuales derivadas de las pistas del creador (@SoWut / Jrk Bgrt):
1. **Hipótesis 1: El Secreto Personal ("Close Friends" + "Better Half")**
   - Identidades de pareja: `Jrk Bgrt`, `Jork Bogart`, `Lucy`, `Lucy Bogart`, `Jacques Fresco & Roxanne Meadows`, `Neo & Trinity`, `Alice & Bob`, `Fuxi & Nuwa`.
   - Cruces con la Fase 3.2: `betterhalf+oneforone`, `lucy+thematrixhasyou`, `1GSMG1+17ucy1`.
   - Anagramas y conceptos: `SalPhaseIon`, `Salvation`, `Alpha and Zion`, `ciao bella`, `the one`.
2. **Hipótesis 2: La "Píldora Púrpura" como Operación de Fusión (XOR / Intercalado / Zip)**
   - Intercalado (Zip) carácter a carácter de las dos mitades de 32 bytes de `tail_64`: directo, inverso y espejo.
   - Intercalado de las dos direcciones Bitcoin: `1GSMG1JC9...` y `17ucy1K9Z...`.
   - Operación XOR byte a byte entre ambas mitades y entre sus hashes SHA-256.
   - Fusión y suma de los primos amarillos (`[71,79,151,167,191]`) y azules (`[7,23,31,47,103,127]`).
3. **Hipótesis 3: "Our first hint is your last command"**
   - El poema completo de la Pista 1 (H1) en formato limpio y comandos imperativos: `gobacktothefirstpuzzlepiece`, `bewarethattherabbitsnestmaycontainawholelotmore`, `hushhush`, `theseedisplanted`.
   - Combinaciones con el flanco `anstoo` de SalPhaseIon.
   - Cifrado Beaufort sobre `tail_64` con claves `THEMATRIXHASYOU`, `RABBIT`, `DUCK`, `YINYANG`, `LUCY`.
   - Inversión de bits y bytes sobre `tail_64`.
4. **Hipótesis 4: La Especificidad Aterradora de Cosmic Duality (Time-Life 1991)**
   - Títulos, subtítulos, ISBNs (`080947535X`), Signatura LoC (`BL65.C8 C67 1991`).
   - Capítulos: `The Primal Division`, `Forces in the Balance`, `Dance of the Opposites`, `The Two Who Are One`, `A world of opposing forces`.
   - Cruces directos con SalPhaseIon (`cosmicduality+salphaseion`).

### 30.2 Resultados Criptográficos
- **Total de candidatos probados:** 588 candidatos $\\times$ 4 modos (literal, sha256hex, lower, upper) $\\times$ 2 KDFs (md5, sha256) + claves crudas de 32 bytes con IV zero/salt $\\approx$ **4,704 decodificaciones AES**.
- **Oráculos evaluados:** `salph_inner` (80 B), `p32_trailing` (80 B) y `cosmic` (1328 B).
- **Hits de padding PKCS#7:** Se detectaron 8 falsos positivos de padding con ratios de caracteres imprimibles entre 34% y 50% (ruido pseudoaleatorio, sin palabras en inglés ni llaves WIF de Bitcoin).
- **Hits válidos reales:** `0`.
- **Conclusión científica:** Las fusiones y cruces directos de estas 4 hipótesis no abren `salph_inner` en su forma textual estándar. La clave requiere un puente operacional adicional o un dato personal no trivial.
"""

with open(doc_path, "a", encoding="utf-8") as f:
    f.write(content)

print("Section 30 appended successfully.")

