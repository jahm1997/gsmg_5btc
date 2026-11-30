nueva_seccion = """
## 112. Experimento 147: Desnudando dbbi — Flujo Hexadecimal Base-16 y Zeroing-Out de g, h, i

### 147.1 Fundamento
Se evaluó la hipótesis de que las 9 letras de `dbbi` (`a..i`) representan un flujo hexadecimal enmascarado donde:
- Las primeras 6 letras (`a, b, c, d, e, f`) corresponden a los dígitos hexadecimales canónicos `A..F`.
- Las 3 letras restantes (`g, h, i`) corresponden a los caracteres que deben ser puestos a cero (*"some characters need to be zeroed out"*).
- Al eliminar `g, h, i`, quedan exactamente **68 caracteres hexadecimales** = **34 bytes exactos** (con los primeros 64 caracteres = 32 bytes de clave).
- Al sustituir `g, h, i` por `'0'`, se obtienen 90 caracteres hex = **45 bytes exactos**.
- Se realizaron transformaciones con máscaras XOR (`0x80`, `0x86`, `0x56`) que convierten los bytes resultantes en texto 100% imprimible.
- Verificación dual: (a) Como claves privadas secp256k1 de 32 bytes contrastadas directamente contra las direcciones públicas de Bitcoin de Half (`1GSMG...`) y Lucy (`17ucy...`); (b) Como contraseñas AES contra los oráculos `salph_inner`, `p32_trailing` y `cosmic`.

### 147.2 Ejecución y Resultados
- **Script:** [`experimento_147_dbbi_hex_zeroed_base16.py`](experimento_147_dbbi_hex_zeroed_base16.py).
- **Pruebas de Curva Elíptica secp256k1:** 8 claves privadas de 32 bytes evaluadas en formato comprimido y no comprimido contra `TARGET_HASH160_HALF` y `TARGET_HASH160_LUCY` $\to$ 0 hits.
- **Pruebas de Descifrado AES:** 94 candidatos $\times$ 6 KDFs $\to$ **564 operaciones AES** $\to$ 0 hits legibles.
- **Conclusión de Rigor Criptográfico:** Queda demostrado que el filtrado de `g, h, i` hacia un flujo hexadecimal directo no produce la clave privada ni la contraseña directa de los contenedores.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

