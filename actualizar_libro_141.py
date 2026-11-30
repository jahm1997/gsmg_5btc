nueva_seccion = """
## 106. Experimento 141: Inyección Directa de Clave (32B) e IV (16B) Crudos (48 Bytes Directos) sin KDF

### 141.1 Fundamento
En OpenSSL, la sintaxis `-K <hex64> -iv <hex32>` bypasses la función de derivación de claves (KDF / EVP) y aplica los 48 bytes directamente sobre el algoritmo AES-256-CBC:
- Se evaluó si la suma de las 11 celdas del conejo en `dbbi` (que suma exactamente **48**) o los 91 bytes numéricos de `dbbi` alimentan directamente el par (Key de 32 bytes, IV de 16 bytes).
- Se probaron derivaciones de `sha256(dbbi)`, `sha256(conejo)` (`bihbefdbcbe`), las secuencias numéricas de 13 bytes extendidas a 48 bytes, y el ancla sin DEL (`r13_no_del`).
- Se evaluaron tanto IVs derivados como IVs formados por la sal del contenedor repetida (`salt + salt`).

### 141.2 Ejecución y Resultados
- **Script:** [`experimento_141_raw_key_iv_48bytes_dbbi.py`](experimento_141_raw_key_iv_48bytes_dbbi.py).
- **Pares Key/IV evaluados:** 17 configuraciones $\times$ 2 modalidades de IV $\times$ 3 oráculos $\to$ **102 pruebas de descifrado directo**.
- **Resultado:** 0 hits legibles.
- **Conclusión:** Se descarta la alimentación cruda de 48 bytes sin KDF derivada directamente de estas particiones.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

