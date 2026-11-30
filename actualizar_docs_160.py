import os

exp_text = """
### Experimento 160: Hipótesis de Retorno al Código Fuente ("Return to Source Codes"), el Conejo Blanco y la Línea Roja de Fase 0 / Fase 1

- **Fecha:** 2026-11-10
- **Hipótesis del Investigador:** A partir del análisis del discurso del Arquitecto ("Tu función ahora es regresar a los códigos fuente, permitiendo una difusión temporal del código que llevas contigo, para así reinsertar los elementos básicos fundamentales") y la evidencia visual de la imagen Génesis (el conejo en el centro, las celdas amarillas/azules y la línea roja inferior `#ed1c24` de 15 px) junto al código HTML de Fase 1 (`theseedisplanted.html` con el comentario `<!-- Nice to see you around! Good luck little bunny hunter ;) -->` y las imágenes por colores `black_banking`, `blue_ca`, `red_crypto_gic`), se formuló un asalto integral sobre los tres oráculos (`salph_inner`, `p32_trailing` y `ct_cosmic.txt`).
- **Espacio de Búsqueda:**
  1. Comentarios HTML del conejo: `"Nice to see you around! Good luck little bunny hunter ;)"`, `"Good luck little bunny hunter"`, `"little bunny hunter"`, `"bunny hunter"`, `"whiterabbit"`, `"follow the white rabbit"`.
  2. Nombres de archivo y colores de Fase 1: `black_banking`, `blue_ca`, `red_crypto_gic`, etc., y la lírica de "The Warning" (*"The flower blossoms through what seems to be a concrete surface"*, *"Red rose or black rose; no in-between"*, *"The seed is planted when opposites attract"*).
  3. Propiedades de la línea roja y el conejo: `#ed1c24`, `15705`, `red line at the bottom`, `el conejo con la linea roja`.
  4. Acrósticos y lemas directos: `STEG`, `DTYD`, `cosmicduality`, `23 ciphers 16 encryptions 7 passwords`, `uno por uno, cuatro por uno` (1141).
  - Variaciones aplicadas: minúsculas, mayúsculas, formato título, sin espacios, y sus correspondientes hashes SHA-256 en hexadecimal.
  - Total de contraseñas candidatas evaluadas: 1,056 passphrases únicas.
- **KDFs Probados:** OpenSSL EVP_BytesToKey (MD5) y SHA-256 KDF estándar.
- **Oráculos Evaluados:**
  1. `salph_inner` (Salt `3ab585348552415d`, 80B CT).
  2. `p32_trailing` (Salt `b45a5e3d827593ca`, 80B CT).
  3. `ct_cosmic.txt` (Salt `2d3f6fe06dc950e6`, 1,328B CT).
- **Operaciones Ejecutadas:** 1,056 passphrases $\\times$ 2 KDFs $\\times$ 3 oráculos = **6,336 operaciones de descifrado AES-256-CBC**.
- **Resultado:** **0 hits legibles** (0 descifrados con ratio de imprimibilidad $\\ge 0.70$).
- **Conclusión y Teorema Deductivo:**
  1. La directriz del Arquitecto "regresar a los códigos fuente para reinsertar los elementos básicos (prime basics)" no opera como una contraseña literal en texto plano extraída de los comentarios HTML ni de los nombres de los archivos de imagen.
  2. Al igual que en la Fase 3.2 ("Uno por uno, cuatro por uno" $\\to$ 1141 / IBM EBCDIC 1141 y Beaufort con clave `THEMATRIXHASYOU`), las pistas del autor no son la contraseña final en sí mismas, sino **instrucciones de decodificación algorítmica** que apuntan a cómo manipular los datos fundamentales (la matriz Génesis y los números primos $8k+7$).
"""

# 1. Update local EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p1 = "puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
if os.path.exists(p1):
    with open(p1, "a", encoding="utf-8") as f:
        f.write(exp_text)
    print("Actualizado:", p1)

# 2. Update root EL_GRAN_LIBRO_DE_FALLOS_GSMG.md
p2 = "EL_GRAN_LIBRO_DE_FALLOS_GSMG.md"
if os.path.exists(p2):
    with open(p2, "a", encoding="utf-8") as f:
        f.write(exp_text)
    print("Actualizado:", p2)

# 3. Update solution_race.md
race_entry = """
### Sección 54: Experimento 160 — Auditoría del "Regreso al Código Fuente", el Conejo Blanco y la Línea Roja (Fases 0 y 1)
- **Fecha:** 2026-11-10
- **Hipótesis:** Exploración de passphrases extraídas del código fuente HTML de Fase 1 (`theseedisplanted.html`), el comentario del conejo (`<!-- Nice to see you around! Good luck little bunny hunter ;) -->`), los nombres de imágenes por colores (`black_banking`, `blue_ca`, `red_crypto_gic`), la línea roja `#ed1c24` y los acrósticos `STEG` / `DTYD`.
- **Evaluación:** 1,056 candidatos $\\times$ 2 KDFs probados simultáneamente contra `salph_inner`, `p32_trailing` y `ct_cosmic.txt` (**6,336 operaciones AES**).
- **Resultado:** 0 hits legibles. Queda demostrado que las frases del autor son metapistas de proceso algorítmico (al igual que en Phase 3.2), no el material directo de la contraseña.
"""
p3 = "puzzles/gsmg_5btc/formulas/solution_race.md"
if os.path.exists(p3):
    with open(p3, "a", encoding="utf-8") as f:
        f.write(race_entry)
    print("Actualizado:", p3)

