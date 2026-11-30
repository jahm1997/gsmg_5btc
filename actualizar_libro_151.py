nueva_seccion = """
## 116. Experimento 151: Las 7 Contraseñas Entrelazadas de la Cadena Canónica y los 7 Filamentos de dbbi

### 151.1 Fundamento
En el discurso del Arquitecto (Fase 3.2), se enfatiza la selección de *"over 23 ciphers, 16 encryptions and/or 7 intertwined passwords"*. Se evaluaron las dos interpretaciones estructurales más rigurosas:
1. **Los 7 Filamentos Entrelazados de dbbi ($7 \\times 13 = 91$):**  
   Al extraer los caracteres con paso 7 (`dbbi[i::7]` para $i=0..6$), se obtienen exactamente 7 hebras de 13 caracteres. Se convirtieron a máscaras binarias de primos (`[437, 6511, 6941, 4057, 8126, 3865, 7999]`) y se evaluaron como secuencias numéricas y alfabéticas.
2. **Las 7 Contraseñas Canónicas Entrelazadas del Puzzle:**  
   Fusión mediante operación XOR de 32 bytes entre los 7 hashes canónicos de las fases resueltas (`theseedisplanted`, `jacquefresco`, `giveitjustonesecond`, `causality`, `ciaobellao`, `thispassword`, `matrixsumlist`), así como sus concatenaciones y cruces con `enter`.

### 151.2 Ejecución y Resultados
- **Script:** [`experimento_151_seven_intertwined_passwords.py`](experimento_151_seven_intertwined_passwords.py).
- **Candidatos evaluados:** 37 variantes de alta condensación criptográfica.
- **Operaciones AES:** **222 pruebas de descifrado** sobre `salph_inner`, `p32_trailing` y `cosmic`.
- **Resultado:** 0 hits legibles.
"""

for path in ['puzzles/gsmg_5btc/EL_GRAN_LIBRO_DE_FALLOS_GSMG.md', 'EL_GRAN_LIBRO_DE_FALLOS_GSMG.md']:
    with open(path, 'a', encoding='utf-8') as f:
        f.write(nueva_seccion)
    print(f"Actualizado: {path}")

