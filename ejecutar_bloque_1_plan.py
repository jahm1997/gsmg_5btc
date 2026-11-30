import json
import string
from collections import Counter

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 chars
faed = bloques['faed'] # 570 chars
abba1 = bloques['abba1'] # 104 bits

with open('tablero_genesis_14x14.json', 'r') as f:
    grid14 = json.load(f)

M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = "".join([chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(M91_real[i].lower()) - ord('a'))) % 26) for i in range(91)])

print("="*80)
print("EJECUTANDO BLOQUE 1 DEL PLAN (PUNTOS 0, 1, 2 Y 3) - DATOS 100% REALES")
print("="*80)

# =========================================================================
# PUNTO 0: CIERRE DE LA PLANTILLA EXACTA DE CARDANO EN DBBI
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 0: CIERRE DE PLANTILLA EXACTA DE CARDANO EN DBBI (91 CHARS)")
print("#"*70)

# Celdas del Triangulo Superior (91 celdas, r < c) y sus colores
triang_sup = [(r, c, grid14[r][c]) for r in range(14) for c in range(14) if r < c]
# Celdas del Triangulo Inferior (91 celdas, r > c)
triang_inf = [(r, c, grid14[r][c]) for r in range(14) for c in range(14) if r > c]

# Ver colores presentes en las 91 celdas del triangulo superior:
colors_sup = [cell[2] for cell in triang_sup]
counts_colors = Counter(colors_sup)
print(f"Distribución de colores en Triángulo Superior (91 celdas): {counts_colors}")

# Extraer s0 segun cada color en Triangulo Superior:
for col_char in ['K', 'W', 'Y', 'B']:
    extracted = "".join([s0[i] for i, cell in enumerate(triang_sup) if cell[2] == col_char])
    print(f"  s0 filtrado por color '{col_char}' en Triángulo Superior (len={len(extracted)}): {extracted}")

# Lo mismo en Triangulo Inferior:
colors_inf = [cell[2] for cell in triang_inf]
print(f"Distribución de colores en Triángulo Inferior (91 celdas): {Counter(colors_inf)}")
for col_char in ['K', 'W', 'Y', 'B']:
    extracted = "".join([s0[i] for i, cell in enumerate(triang_inf) if cell[2] == col_char])
    print(f"  s0 filtrado por color '{col_char}' en Triángulo Inferior (len={len(extracted)}): {extracted}")

# Condicion matematica de las ventanas nativas conocidas:
# Sabemos que [21..26] (youwon) y [71..74] (desk) caen nativamente en s0.
# Que tienen en comun esas posiciones en dbbi y M91?
ventanas = list(range(21, 27)) + list(range(71, 75))
print(f"\nAnalizando propiedades matematicas de las ventanas {ventanas}:")
print(f"dbbi en ventanas: {''.join([dbbi[i] for i in ventanas])}")
print(f"M91 en ventanas:  {''.join([M91_real[i] for i in ventanas])}")
print(f"s0 en ventanas:   {''.join([s0[i] for i in ventanas])}")

# =========================================================================
# PUNTO 1: CIFRADO DE BACON DE 5 BITS SOBRE FAED (570 / 5 = 114 LETRAS)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 1: CIFRADO DE BACON DE 5 BITS SOBRE FAED (570 CARACTERES -> 114 LETRAS)")
print("#"*70)

# Alfabeto Bacon tradicional de 24 letras (I=J, U=V):
bacon24 = {
    '00000':'A', '00001':'B', '00010':'C', '00011':'D', '00100':'E',
    '00101':'F', '00110':'G', '00111':'H', '01000':'I', '01001':'K',
    '01010':'L', '01011':'M', '01100':'N', '01101':'O', '01110':'P',
    '01111':'Q', '01200':'R', '10000':'R', '10001':'S', '10010':'T',
    '10011':'U', '10100':'W', '10101':'X', '10110':'Y', '10111':'Z'
}
# Alfabeto Bacon moderno de 26 letras:
bacon26 = {
    f"{i:05b}": chr(ord('A') + i) for i in range(26)
}

def decode_bacon(bitstr):
    res24 = []
    res26 = []
    for i in range(0, len(bitstr), 5):
        chunk = bitstr[i:i+5]
        if len(chunk) == 5:
            res24.append(bacon24.get(chunk, '?'))
            res26.append(bacon26.get(chunk, '?'))
    return "".join(res24), "".join(res26)

# Reglas de mapeo binario sobre faed (570 chars en 'a'..'i' = 1..9):
# 1. Regla Vocal/Consonante: {a,e,i} vs {b,c,d,f,g,h}
vocales = {'a', 'e', 'i'}
bits_voc1 = "".join(['0' if c in vocales else '1' for c in faed])
bits_voc0 = "".join(['1' if c in vocales else '0' for c in faed])

# 2. Regla Paridad: pares {b,d,f,h} vs impares {a,c,e,g,i}
impares = {'a', 'c', 'e', 'g', 'i'}
bits_par0 = "".join(['0' if c in impares else '1' for c in faed])
bits_par1 = "".join(['1' if c in impares else '0' for c in faed])

# 3. Regla Mitad del Alfabeto (1..4 vs 6..9, 'e'=5)
bits_mitad_a = "".join(['0' if c <= 'd' else ('1' if c >= 'f' else '0') for c in faed])
bits_mitad_b = "".join(['0' if c <= 'e' else '1' for c in faed])

# 4. Regla Primalidad en digitos: {2,3,5,7} = {b,c,e,g}
primos_dig = {'b', 'c', 'e', 'g'}
bits_prim1 = "".join(['1' if c in primos_dig else '0' for c in faed])
bits_prim0 = "".join(['0' if c in primos_dig else '1' for c in faed])

bacon_candidates = [
    ("Vocal=0, Consonante=1", bits_voc1),
    ("Vocal=1, Consonante=0", bits_voc0),
    ("Impar=0, Par=1", bits_par0),
    ("Impar=1, Par=0", bits_par1),
    ("Mitad a-d=0, f-i=1 (e=0)", bits_mitad_a),
    ("Mitad a-e=0, f-i=1", bits_mitad_b),
    ("Primo(2,3,5,7)=1, Comp=0", bits_prim1),
    ("Primo(2,3,5,7)=0, Comp=1", bits_prim0),
]

palabras_clave = ["the", "and", "key", "btc", "won", "desk", "pass", "yin", "yang", "half", "coin", "salph", "enter"]

for name, bitstr in bacon_candidates:
    t24, t26 = decode_bacon(bitstr)
    # Buscar palabras en t24 y t26
    h24 = [w for w in palabras_clave if w in t24.lower()]
    h26 = [w for w in palabras_clave if w in t26.lower()]
    print(f"\nRegla Bacon: {name} (114 letras)")
    print(f"  Bacon24: {t24[:45]}... | Hits: {h24}")
    print(f"  Bacon26: {t26[:45]}... | Hits: {h26}")

# =========================================================================
# PUNTO 2: CIFRADO NIHILISTA (MATRIZ POLYBIUS 5x5 + CLAVE ADITIVA)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 2: CIFRADO NIHILISTA (MATRIZ POLYBIUS 5x5 + CLAVE ADITIVA)")
print("#"*70)

# Construir matriz de Polybius clasica con clave
def get_polybius_5x5(key="SALPHASEION"):
    # Alfabeto sin J (I=J)
    alpha = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    seen = set()
    grid_chars = []
    for c in key.upper().replace('J', 'I'):
        if c in alpha and c not in seen:
            seen.add(c)
            grid_chars.append(c)
    for c in alpha:
        if c not in seen:
            seen.add(c)
            grid_chars.append(c)
    # Mapeo char -> 2 digitos (11..55)
    char_to_coord = {}
    coord_to_char = {}
    for idx, c in enumerate(grid_chars):
        r = idx // 5 + 1
        col = idx % 5 + 1
        coord = r * 10 + col
        char_to_coord[c] = coord
        coord_to_char[coord] = c
    return char_to_coord, coord_to_char

# Convertir los 570 digitos de faed a 285 pares de numeros de dos digitos
# Digitos 1..9 de faed
faed_digits = [ord(c) - ord('a') + 1 for c in faed]
pares_faed = [faed_digits[i]*10 + faed_digits[i+1] for i in range(0, len(faed_digits)-1, 2)] # 285 pares

print(f"Muestra de primeros 10 pares de faed (de 285 totales): {pares_faed[:10]}")

for key_nih in ["YIN", "YANG", "VIC", "ENTER", "SALPH", "PASS"]:
    char_map, coord_map = get_polybius_5x5("SALPHASEION")
    key_coords = [char_map[c] for c in key_nih if c in char_map]
    if not key_coords: continue
    
    # Restar clave aditiva periodicamente: texto = (par - key_coord)
    dec_chars = []
    for i, p in enumerate(pares_faed):
        k = key_coords[i % len(key_coords)]
        diff = p - k
        dec_chars.append(coord_map.get(diff, '?'))
    dec_str = "".join(dec_chars)
    hits = [w for w in palabras_clave if w in dec_str.lower()]
    valid_ratio = sum(1 for c in dec_chars if c != '?') / len(dec_chars)
    print(f"Nihilista Clave '{key_nih}': {valid_ratio*100:.1f}% pares válidos en Polybius | Muestra: {dec_str[:35]}... | Hits: {hits}")

# =========================================================================
# PUNTO 3: OPERACION XOR CRIPTO-NATIVA (ONE-TIME PAD ENTRE SEL1 Y SEL0)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 3: OPERACION XOR CRIPTO-NATIVA (sel1: 56 letras, sel0: 48 letras)")
print("#"*70)

primes_570 = [p for p in range(2, 571) if all(p % d != 0 for d in range(2, int(p**0.5) + 1))][:104]
bits_1 = [i for i, b in enumerate(abba1) if b == 'b']
bits_0 = [i for i, b in enumerate(abba1) if b == 'a']
sel1 = "".join([faed[primes_570[i]-1] for i in bits_1]) # 56 chars
sel0 = "".join([faed[primes_570[i]-1] for i in bits_0]) # 48 chars

print(f"sel1 (len={len(sel1)}): {sel1}")
print(f"sel0 (len={len(sel0)}): {sel0}")

# 1. XOR a nivel ASCII entre sel1[:48] y sel0
xor_ascii = bytes([ord(c1) ^ ord(c0) for c1, c0 in zip(sel1[:48], sel0)])
print(f"XOR ASCII (hex): {xor_ascii.hex()}")
print(f"XOR ASCII (chars legibles): {''.join([chr(b) if 32 <= b <= 126 else '.' for b in xor_ascii])}")

# 2. XOR / Resta modular a nivel de indices (0..8) modulo 9 y modulo 26
s1_nums = [ord(c) - ord('a') for c in sel1[:48]]
s0_nums = [ord(c) - ord('a') for c in sel0]

xor_mod9 = "".join([chr(ord('a') + (n1 ^ n0) % 9) for n1, n0 in zip(s1_nums, s0_nums)])
resta_mod9 = "".join([chr(ord('a') + (n1 - n0) % 9) for n1, n0 in zip(s1_nums, s0_nums)])
resta_mod26 = "".join([chr(ord('a') + (n1 - n0) % 26) for n1, n0 in zip(s1_nums, s0_nums)])

print(f"XOR a nivel 0..8 mod 9:   {xor_mod9}")
print(f"Resta (sel1 - sel0) mod 9:  {resta_mod9}")
print(f"Resta (sel1 - sel0) mod 26: {resta_mod26}")

# 3. XOR de faed (570) contra 'salphaseion' repetido (nivel mod 9 / mod 26)
k_salph = ("salphaseion" * (570 // 11 + 1))[:570]
faed_salph_mod26 = "".join([chr(ord('a') + ((ord(faed[i]) - ord('a')) - (ord(k_salph[i]) - ord('a'))) % 26) for i in range(570)])
hits_salph = [w for w in palabras_clave if w in faed_salph_mod26]
print(f"\nfaed - 'salphaseion' mod 26: {faed_salph_mod26[:45]}... | Hits: {hits_salph}")

print("\n" + "="*80)
print("BLOQUE 1 EJECUTADO Y AUDITADO AL 100%")
print("="*80)

