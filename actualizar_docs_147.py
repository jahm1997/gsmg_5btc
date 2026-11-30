nueva_sec41 = """
## 41. Desnudando dbbi — Flujo Hexadecimal Base-16 y Zeroing-Out de g, h, i (Experimento 147)

### 41.1 Planteamiento y Evidencia
Tratamiento de las letras `a..f` como dígitos hexadecimales directos y `g, h, i` como caracteres nulos/filtrados:
- Produce 68 caracteres hex (34 bytes), y con reemplazo `'0'` produce 90 caracteres hex (45 bytes).
- Máscaras XOR `0x80`, `0x86` generan texto 100% imprimible.
- **Auditoría Dual:**
  - 8 verificaciones de curva elíptica secp256k1 directas contra las wallets de 5 BTC (`1GSMG...` y `17ucy...`).
  - 564 pruebas de descifrado AES sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Script:** [`experimento_147_dbbi_hex_zeroed_base16.py`](../experimento_147_dbbi_hex_zeroed_base16.py).
- **Resultado:** 0 hits en Bitcoin, 0 hits en AES.
"""

with open('puzzles/gsmg_5btc/formulas/solution_race.md', 'a', encoding='utf-8') as f:
    f.write(nueva_sec41)
print("Actualizado formulas/solution_race.md")

p = r'C:\Users\jahm1997\.gemini\antigravity\brain\357acab8-20e9-4477-80d1-fd5a000ec0fd\PANORAMA_MAESTRO_DEFINITIVO_GSMG.md'
nueva_sec28 = """

---

## 28. Experimento 147: Desnudando dbbi — Flujo Hexadecimal Base-16 y Zeroing-Out de g, h, i

- **Objetivo:** Auditar si el filtrado de las letras no-hexadecimales `g, h, i` de `dbbi` genera la clave privada de Bitcoin de 32 bytes o la clave de los contenedores AES.
- **Métricas:** 8 pruebas secp256k1 contra las wallets de 5 BTC + 94 candidatos AES $\to$ **564 operaciones AES**.
- **Resultado:** 0 hits en Bitcoin, 0 hits en AES.
- **Teorema:** `dbbi` no es una clave privada en hexadecimal crudo con caracteres de escape.
"""
with open(p, 'a', encoding='utf-8') as f:
    f.write(nueva_sec28)
print("Actualizado PANORAMA_MAESTRO_DEFINITIVO_GSMG.md")

