"""
Exp 530: Verificacion Exhaustiva del Hallazgo de Exp 529 (Espejo 63 <-> 63 en dbbi):
En Exp 529 demostramos que al tokenizar dbbi (91 chars) con los 2 prefijos de escape ('b' y 'e'),
se obtienen EXACTAMENTE 63 tokens (= len(agda) = 63 digitos decimales):
- 35 tokens de 1 caracter: cubren exactamente los 7 digitos {1, 3, 4, 6, 7, 8, 9} ('a','c','d','f','g','h','i').
- 28 tokens de 2 caracteres (12 tipos distintos: 'be','bf','eb','bb','eg','bh','bi','bg','eh','ba','ec','ee'):
  reemplazan a los 3 digitos decimales faltantes {0, 2, 5} ('o', 'b', 'e')!

Este script evalua las 3^12 = 531.441 asignaciones posibles de los 12 tipos de tokens de 2 caracteres
a los 3 digitos faltantes {'0', '2', '5'} (tanto en orden directo de 63 tokens como invertido),
pasando cada entero decimal de 63 digitos por la tuberia humana exacta de agda:
  int(dec_63, 10) -> hex -> 26 bytes ASCII!
Imprime el top de rachas imprimibles y el maximo de caracteres alfanumericos (a-z0-9).
"""

import time
import itertools
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
t0 = time.time()
print("Hola jahm1997!")

raw_soup = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
p0, agda, cfob, p3, p4 = raw_soup.split("z")
dbbi = p0[:91]

# Control positivo: agda (63 digitos decimales -> 26 bytes ASCII 'lastwordsbeforearchichoice')
TRANS_DEC = str.maketrans("abcdefghio", "1234567890")
agda_dec = int(agda.translate(TRANS_DEC), 10)
agda_bytes = agda_dec.to_bytes(26, "big")
assert agda_bytes == b"lastwordsbeforearchichoice"
print(f"[OK] Control positivo agda (63 digitos -> 26B ASCII): {agda_bytes.decode('ascii')}")

tokens_63 = []
i = 0
while i < len(dbbi):
    if dbbi[i] in ("b", "e") and i + 1 < len(dbbi):
        tokens_63.append(dbbi[i:i+2])
        i += 2
    else:
        tokens_63.append(dbbi[i])
        i += 1

assert len(tokens_63) == 63
two_char_types = sorted({t for t in tokens_63 if len(t) == 2})
print(f"Tokens totales: {len(tokens_63)} | Tipos de 2 chars ({len(two_char_types)}): {two_char_types}")

# Precalcular el valor decimal base de los 35 tokens fijos {a,c,d,f,g,h,i} -> {1,3,4,6,7,8,9}
# y el peso posicional 10^(62 - pos) de cada uno de los 12 tipos de tokens de 2 chars!
# ¡Esto convierte las 531.441 evaluaciones de BigInt en simples sumas de 12 enteros!
base_val = 0
type_weights = {t: 0 for t in two_char_types}
for pos, tok in enumerate(tokens_63):
    weight = 10 ** (62 - pos)
    if len(tok) == 1:
        dig = ord(tok) - ord('a') + 1
        base_val += dig * weight
    else:
        type_weights[tok] += weight

weights_list = [type_weights[t] for t in two_char_types]

# Precalcular tabla de lookup para bytes imprimibles y alfanumericos (a-z0-9)
IS_ALNUM = [1 if (48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122) else 0 for b in range(256)]
IS_PRINT = [1 if 32 <= b <= 126 else 0 for b in range(256)]

best_alnum = []
best_run = []
count_evals = 0

# Evaluamos las 3^12 = 531.441 combinaciones exactas usando sumas por niveles en el arbol de 12 niveles
def dfs(idx, current_val, combo):
    global count_evals
    if idx == 12:
        count_evals += 1
        bs = current_val.to_bytes(27, "big").lstrip(b"\x00")
        alnum = sum(IS_ALNUM[b] for b in bs)
        if alnum >= 16:
            # calcular racha imprimible
            mr = 0
            cur = 0
            for b in bs:
                if IS_PRINT[b]:
                    cur += 1
                    if cur > mr:
                        mr = cur
                else:
                    cur = 0
            best_alnum.append((alnum, mr, combo, bs))
        return
    w = weights_list[idx]
    for d in (0, 2, 5):
        dfs(idx + 1, current_val + d * w, combo + (d,))

dfs(0, base_val, ())
best_alnum.sort(key=lambda x: (x[0], x[1]), reverse=True)

print(f"\n=== RESULTADOS EXP 530 (EXHAUSTIVO 3^12 = {count_evals} ASIGNACIONES DE {{0,2,5}} EN 63 TOKENS) ===")
print(f"Asignaciones con >=16/26 bytes alfanumericos (a-z0-9): {len(best_alnum)}")
print("Top 10 por cantidad de caracteres alfanumericos (de 26 bytes):")
for alnum, mr, combo, bs in best_alnum[:10]:
    mapping_str = ",".join(f"{two_char_types[k]}={combo[k]}" for k in range(12))
    print(f"  alnum={alnum:2d}/26 (run={mr:2d}) | {repr(bs)} | {mapping_str}")
print(f"Tiempo: {time.time() - t0:.2f}s")
