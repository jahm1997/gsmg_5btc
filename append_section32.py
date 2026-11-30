doc_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"

content = """

---

## 32. EXPERIMENTO 177: LAST WORDS BEFORE ARCHI CHOICE IS THIS PASSWORD

### 32.1 Hipótesis
En SalPhaseIon, los bloques separados por `**z**` presentan la secuencia literal:
`lastwordsbeforearchichoice` $\\to$ `z` $\\to$ `thispassword` $\\to$ `z` $\\to$ `shabef our first hint is your last command`.
Se planteó la hipótesis semántica de que las últimas palabras antes de la elección del Arquitecto en *The Matrix Reloaded* (mencionadas por Jrk en Telegram msg #8518 como *"Hope.."*) constituyen la contraseña (`thispassword`) que abre `salph_inner`.

### 32.2 Batería de Pruebas
Se evaluaron 163 variantes:
1. *Hope*, *Hope..*, *Hope.*, y el discurso completo: *"Hope. It is the quintessential human delusion, simultaneously the source of your greatest strength, and your greatest weakness."*
2. *"She is going to die and there is nothing you can do to stop it"*.
3. *"If I were you, I would hope that we don't meet again"*.
4. *"We won't"*, *"The problem is choice"*, *"Trinity"*.
5. Las frases literales de los bloques: `lastwordsbeforearchichoice`, `thispassword` y sus concatenaciones.
6. Cruces con `shabef` (SHA-256) con y sin salto de línea (`\\n`), y combinaciones simétricas con `ourfirsthintisyourlastcommand` y `anstoo`.

### 32.3 Resultados
- **Total de decodificaciones AES ejecutadas:** $\\approx$ 1,304 pruebas.
- **Hits de padding PKCS#7:** Se detectaron colisiones de padding pero con ratios de caracteres imprimibles de 30% a 42% (ruido binario, sin texto legible ni llaves WIF).
- **Hits válidos reales:** `0`.
- **Conclusión:** Las frases textuales del Arquitecto y la frase literal `thispassword` no son la contraseña directa de `salph_inner`.
"""

with open(doc_path, "a", encoding="utf-8") as f:
    f.write(content)

print("Section 32 appended successfully.")

