nueva_sec31 = """
## 31. Asalto Integral con 'shabef our first hint is your last command' + anstoo + dbbi + Rab-bit (Experimento 134)

### 31.1 Planteamiento y Evidencia Documental
A partir de la inspección de la estructura interna del HTML de SalPhaseIon y del catálogo de intentos documentados (`hj_content_attempts.js`), se contrastó la auto-etiquetación de los bloques:
- Las etiquetas binarias se decodifican solas: `matrixsumlist` (104 bits) y `enter` (40 bits).
- Las etiquetas numéricas se decodifican solas: `agda` $\to$ `lastwordsbeforearchichoice` y `cfob` $\to$ `thispassword`.
- `dbbi` (91 letras) y `faed` (570 letras) son los **únicos bloques que no se auto-etiquetan**, demostrando que son los bloques de datos brutos del endgame.
- Se evaluó exhaustivamente la directriz envolvente de `salph_inner` (`shabef our first hint is your last command` ... `salph_inner` ... `shabef anstoo`) combinando:
  - Primer hint: *"theflowerblossomsthroughwhatseemstobeaconcretesurface"* (hash `5ac40783...`) y pistas del nido del conejo.
  - Último comando: comandos de fases resueltas, elecciones del Arquitecto, OpenSSL.
  - Respuestas matemáticas de `dbbi`: matrices $13 \times 7$, sumas de primos, token `1812bit`, coordenadas del conejo.
- **Script:** [`experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py`](../experimento_134_shabef_firsthint_lastcmd_dbbi_salph.py).
- **Operaciones Ejecutadas:** **86,358 pruebas de descifrado AES** (14,393 candidatos $\times$ 3 oráculos $\times$ 2 KDFs).
- **Resultado:** 0 hits legibles.
- **Conclusión:** Se descarta la concatenación directa de frases. La clave para abrir `salph_inner` y extraer `yinyang` reside en la resolución criptográfica interna de la matriz $13 \times 7$ de `dbbi`.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec31)
print("Actualizado formulas/solution_race.md")

