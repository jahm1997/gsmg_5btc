import json

with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    sopa = f.read().strip()
parte0 = sopa.split('z')[0]
dbbi = parte0[:91]
faed = parte0[91+104:]

def tokenize_ab(s):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in {'a', 'b'}:
            if i + 1 < len(s):
                tokens.append(s[i:i+2])
                i += 2
            else:
                tokens.append(s[i])
                i += 1
        else:
            tokens.append(s[i])
            i += 1
    return tokens

tokens_d = tokenize_ab(dbbi)
tokens_f = tokenize_ab(faed)

def t2n(t):
    if len(t) == 1:
        return ord(t) - ord('a') + 1
    else:
        d1 = ord(t[0]) - ord('a') + 1
        d2 = ord(t[1]) - ord('a') + 1
        return d1 * 10 + d2

all_tokens = tokens_d + tokens_f
all_vals = [t2n(t) for t in all_tokens]

print('=== 1. VERIFICACION DE TOKENS a Y b ===')
tokens_a_d = [t for t in tokens_d if t.startswith('a')]
tokens_b_d = [t for t in tokens_d if t.startswith('b')]
tokens_s_d = [t for t in tokens_d if len(t) == 1]

tokens_a_f = [t for t in tokens_f if t.startswith('a')]
tokens_b_f = [t for t in tokens_f if t.startswith('b')]
tokens_s_f = [t for t in tokens_f if len(t) == 1]

print(f'dbbi: simples={len(tokens_s_d)}, a_tokens={len(tokens_a_d)}, b_tokens={len(tokens_b_d)}')
print(f'faed: simples={len(tokens_s_f)}, a_tokens={len(tokens_a_f)}, b_tokens={len(tokens_b_f)}')
print(f'TOTAL: simples={len(tokens_s_d)+len(tokens_s_f)}, a_tokens={len(tokens_a_d)+len(tokens_a_f)}, b_tokens={len(tokens_b_d)+len(tokens_b_f)}')

str_b_all = ''.join(t[1] for t in tokens_b_d + tokens_b_f)
str_a_all = ''.join(t[1] for t in tokens_a_d + tokens_a_f)
str_b_faed = ''.join(t[1] for t in tokens_b_f)
str_a_faed = ''.join(t[1] for t in tokens_a_f)

print(f'\nCadena 62 tokens b: {str_b_all} (len {len(str_b_all)})')
print(f'Cadena 47 tokens a: {str_a_all} (len {len(str_a_all)})')
print(f'Cadena 42 tokens b faed: {str_b_faed} (len {len(str_b_faed)})')
print(f'Cadena 45 tokens a faed: {str_a_faed} (len {len(str_a_faed)})')

print('\n=== 2. CORTE YOUWON EN dbbi (INDICES 0..26 vs 27..90) ===')
raw_youwon = dbbi[:27]
raw_tail64 = dbbi[27:]
tok_youwon = tokenize_ab(raw_youwon)
tok_tail64 = tokenize_ab(raw_tail64)
print(f'raw_youwon len: {len(raw_youwon)} -> tokens: {len(tok_youwon)}')
print(f'Tokens youwon: {tok_youwon}')
print(f'Suma longitudes tokens youwon: {sum(len(t) for t in tok_youwon)}')
print(f'raw_tail64 len: {len(raw_tail64)} -> tokens: {len(tok_tail64)}')
print(f'Suma tokens: {len(tok_youwon)} + {len(tok_tail64)} = {len(tok_youwon) + len(tok_tail64)} (total dbbi: {len(tokens_d)})')

x_pos = [27, 36, 56, 69, 78]
char_idx = 0
tok_at_x = {}
for i_tok, t in enumerate(tokens_d):
    tok_len = len(t)
    for offset in range(tok_len):
        if char_idx + offset in x_pos:
            tok_at_x[char_idx + offset] = (i_tok, t, offset)
    char_idx += tok_len

print('\nTokens de dbbi en las 5 posiciones de x:')
for pos in x_pos:
    it, tok, off = tok_at_x[pos]
    print(f'  char idx {pos}: token {it} = {tok} (offset {off})')

print('\n=== 3. ANALISIS DE LOS 24 BLOQUES DE 23 TOKENS (YIN-YANG 210) ===')
sums_24 = [sum(all_vals[i*23 : (i+1)*23]) for i in range(24)]
print('Sumas de los 24 bloques:', sums_24)

# Posiciones de celdas amarillas y azules en Genesis 14x14
# Celdas coloreadas en Genesis (24 pasos de la espiral que son multiplos de 8: k*8):
# De MAPA_GSMG.html / yellowblueprimes:
# 9 Amarillas en indices (1-based): [5, 9, 10, 15, 18, 19, 21, 22, 24]
# 15 Azules en indices (1-based): [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]
yellow_indices_1b = [5, 9, 10, 15, 18, 19, 21, 22, 24]
blue_indices_1b = [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]

yellow_sums = [sums_24[i-1] for i in yellow_indices_1b]
blue_sums = [sums_24[i-1] for i in blue_indices_1b]

print(f'\n9 bloques Amarillos: {yellow_sums} -> Suma: {sum(yellow_sums)}, Media: {sum(yellow_sums)/9:.2f}')
print(f'15 bloques Azules: {blue_sums} -> Suma: {sum(blue_sums)}, Media: {sum(blue_sums)/15:.2f}')
print(f'Suma total: {sum(yellow_sums) + sum(blue_sums)}')

# Suma parcial de las primeras 7 amarillas:
print(f'Primeras 7 amarillas: {yellow_sums[:7]} -> Suma: {sum(yellow_sums[:7])}')

# Desviaciones respecto a 210
devs = [s - 210 for s in sums_24]
print('\nDesviaciones respecto a 210 (S_k - 210):', devs)
print('Suma de desviaciones:', sum(devs))
pos_devs = [d for d in devs if d > 0]
neg_devs = [d for d in devs if d < 0]
zero_devs = [d for d in devs if d == 0]
print(f'Positivos (>210, Yang): {len(pos_devs)} bloques, valores: {[sums_24[i] for i, d in enumerate(devs) if d > 0]}, suma devs: +{sum(pos_devs)}')
print(f'Negativos (<210, Yin):  {len(neg_devs)} bloques, valores: {[sums_24[i] for i, d in enumerate(devs) if d < 0]}, suma devs: {sum(neg_devs)}')
print(f'Iguales a 210: {len(zero_devs)} bloques')

print('\n=== 4. ANALISIS MATRIZ 23 x 24 TOKENS (COLUMNAS) ===')
# Transpuesta: 23 columnas de 24 tokens (leidas verticalmente)
col_sums_23 = [sum(all_vals[r*23 + c] for r in range(24)) for c in range(23)]
print('Sumas de las 23 columnas (de 24 tokens cada una):', col_sums_23)
print('Suma total de las 23 columnas:', sum(col_sums_23))
print('Media por columna:', sum(col_sums_23) / 23)
print('Como caracteres chr(col_sums % 256):', ''.join(chr(s % 256) if 32 <= (s % 256) <= 126 else f'[{s}]' for s in col_sums_23))
