sec25_text = """
---

## 25. Asalto Canónico de Encapsulación 'shabef ... anstoo' (Experimento 127)

### 25.1 Deconstrucción de los Dos Extremos del Candado
El oráculo `salph_inner` está flanqueado por:
- Encabezado: `shabef our first hint is your last command`
- Pie: `shabef anstoo`
Se evaluaron 8,201 combinaciones del producto cruzado entre el Extremo 1 (Hash #225 `5ac40783...`, preimagen `theflowerblossoms...`, Hash Génesis `89727c59...`, preimagen `GSMGIO5BTC...`) y el Extremo 2 (`IN CASE YOU MANAGE TO CRACK THIS...`, `HALF AND BETTER HALF`, `ciaobellao`, `theone`, `Lucy`).

### 25.2 Resultados Criptográficos
Mediante `experimento_127_shabef_anstoo_cadena_canonica.py`, se ejecutaron **131,216 operaciones de descifrado AES** sobre los candados de 80 bytes (`salph_inner` y `p32_trailing`) bajo todas las variantes de concatenación de texto plano y hashes SHA-256 (`h1 + h2`, `h1 + text`, etc.), con separadores canónicos (`\n`, `enter`, `:`).
- **Resultado:** 0 hits legibles.
- **Conclusión Técnica:** La frase *"our first hint is your last command"* combinada con *"anstoo"* no opera como una clave alfanumérica de yuxtaposición superficial entre fases. La resolución requiere la operación analítica sobre `dbbi` y `faed`.
"""

with open("puzzles/gsmg_5btc/formulas/solution_race.md", "a", encoding="utf-8") as f:
    f.write(sec25_text)
print("Section 25 appended to solution_race.md")
