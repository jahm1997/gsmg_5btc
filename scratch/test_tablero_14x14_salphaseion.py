import sys, json, os, hashlib
sys.path.insert(0, '.')
import gsmg_oracle

candados = gsmg_oracle.cargar_4_candados()
salph_ct = candados['ct_salphaseion.txt']
p32_ct = candados['ct_p32_trailing.txt']

with open('bloques_salphaseion.json', 'r') as f:
    d = json.load(f)

dbbi = d['dbbi']
M91 = 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'
# Diagonal de 14 caracteres de Phase 3.2
diag14 = 'FUBCDORA.LETHI'

# Construir el tablero exacto de 14x14
# r: 0..13, c: 0..13
grid = [['' for _ in range(14)] for _ in range(14)]

# 1. Diagonal: r == c
for i in range(14):
    grid[i][i] = diag14[i]

# 2. Triángulo superior: r < c con M91
m_idx = 0
for r in range(13):
    for c in range(r + 1, 14):
        grid[r][c] = M91[m_idx]
        m_idx += 1
assert m_idx == 91, f'M91 consumió {m_idx} chars'

# 3. Triángulo inferior: r > c con dbbi
d_idx = 0
for r in range(1, 14):
    for c in range(r):
        grid[r][c] = dbbi[d_idx]
        d_idx += 1
assert d_idx == 91, f'dbbi consumió {d_idx} chars'

print('=== TABLERO 14x14 ENSAMBLADO ===')
for r in range(14):
    print(f'F{r:02d}: ' + ' '.join(grid[r]))

candidates = set()

# RUTA 1: Reflexión Transpuesta Celda a Celda (r, c) <-> (c, r)
pairs = []
for r in range(13):
    for c in range(r + 1, 14):
        m_char = grid[r][c] # de M91
        d_char = grid[c][r] # de dbbi
        pairs.append((m_char, d_char))

assert len(pairs) == 91

# Operaciones celda a celda
for mod in [26, 25]:
    # (M91 - dbbi) % mod
    sub_m_d = ''.join(chr(97 + (ord(m.lower()) - ord(d_c.lower())) % mod) for m, d_c in pairs)
    # (dbbi - M91) % mod
    sub_d_m = ''.join(chr(97 + (ord(d_c.lower()) - ord(m.lower())) % mod) for m, d_c in pairs)
    # (M91 + dbbi) % mod
    add_m_d = ''.join(chr(97 + (ord(m.lower()) - 97 + ord(d_c.lower()) - 97) % mod) for m, d_c in pairs)
    
    candidates.add(sub_m_d)
    candidates.add(sub_d_m)
    candidates.add(add_m_d)

print('\nRuta 1 (Reflexión Transpuesta 91 pares):')
print('  (M91 - dbbi) mod 26:', sub_m_d[:50], '...')
print('  (dbbi - M91) mod 26:', sub_d_m[:50], '...')

# RUTA 2: Recorrido en Espiral de Fase 0 (El Camino del Conejo)
def get_spiral(matrix, clockwise=False):
    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1
    res = []
    if not clockwise: # Antihorario como Fase 0
        while top <= bottom and left <= right:
            # Bajar por columna izquierda
            for r in range(top, bottom + 1):
                res.append(matrix[r][left])
            left += 1
            # Derecha por fila inferior
            for c in range(left, right + 1):
                res.append(matrix[bottom][c])
            bottom -= 1
            # Subir por columna derecha
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    res.append(matrix[r][right])
                right -= 1
            # Izquierda por fila superior
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    res.append(matrix[top][c])
                top += 1
    else: # Horario
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                res.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):
                res.append(matrix[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    res.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    res.append(matrix[r][left])
                left += 1
    return ''.join(res)

spiral_ccw = get_spiral(grid, clockwise=False)
spiral_cw = get_spiral(grid, clockwise=True)
candidates.add(spiral_ccw)
candidates.add(spiral_cw)
candidates.add(spiral_ccw[::-1])
candidates.add(spiral_cw[::-1])
print('\nRuta 2 (Espiral 196 chars):')
print('  Espiral Antihoraria (Fase 0):', spiral_ccw[:60], '...')
print('  Espiral Horaria:', spiral_cw[:60], '...')

# RUTA 3: Proyección de los 24 Primos (yellowblueprimes)
BLUE = [(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(9,2),(12,1),(13,2),(8,13),(11,8),(13,10)]
YELLOW = [(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)]

blue_chars = ''.join(grid[r][c] for r, c in BLUE)
yellow_chars = ''.join(grid[r][c] for r, c in YELLOW)
ybp_chars = blue_chars + yellow_chars
ybp_sorted = ''.join(grid[r][c] for r, c in sorted(BLUE + YELLOW))

candidates.add(blue_chars)
candidates.add(yellow_chars)
candidates.add(ybp_chars)
candidates.add(ybp_sorted)
print('\nRuta 3 (24 Primos):')
print('  Azules (15):', blue_chars)
print('  Amarillos (9):', yellow_chars)
print('  YBP combinado (24):', ybp_chars)

# RUTA 4: Borde Derecho y Columnas Clave
col13 = ''.join(grid[r][13] for r in range(14))
col12 = ''.join(grid[r][12] for r in range(14))
candidates.add(col13)
candidates.add(col12)
candidates.add('NEEDFUNDSTOLIVE')
candidates.add('needfundstolive')

# Expansión de candidatos (minúsculas, mayúsculas, sha256hex)
all_test_cands = set()
for c in candidates:
    all_test_cands.add(c)
    all_test_cands.add(c.lower())
    all_test_cands.add(c.upper())
    all_test_cands.add(hashlib.sha256(c.encode()).hexdigest())
    all_test_cands.add(hashlib.sha256(c.lower().encode()).hexdigest())
    # Ventanas de 32 y 64 si la longitud es mayor
    if len(c) > 32:
        all_test_cands.add(c[:32])
        all_test_cands.add(c[:32].lower())
        all_test_cands.add(c[-32:])
        all_test_cands.add(c[-32:].lower())
    if len(c) > 64:
        all_test_cands.add(c[:64])
        all_test_cands.add(c[:64].lower())

print(f'\nTotal contraseñas a probar en ct_salphaseion.txt: {len(all_test_cands)}')

hits = []
for pw in all_test_cands:
    pw_bytes = pw.encode('utf-8')
    for target_name, ct in [('ct_salphaseion.txt', salph_ct), ('ct_p32_trailing.txt', p32_ct)]:
        salt = ct[8:16]
        payload = ct[16:]
        for md in ['sha256', 'md5']:
            k, iv = gsmg_oracle.openssl_kdf(pw_bytes, salt, md)
            pt = gsmg_oracle.decrypt_aes_cbc(payload, k, iv)
            ev = gsmg_oracle.evaluate_plaintext(pt)
            if ev and ev.get('valido'):
                hits.append((target_name, pw, md, ev))

print(f'Total Aciertos Válidos: {len(hits)}')
if hits:
    print('¡¡¡BINGO CRIPTOGRAFICO!!!')
    for h in hits:
        print(f'  Target: {h[0]}, Pass: {h[1]}, KDF: {h[2]}')
        print(f'  Plaintext: {h[3]}')
else:
    print('0 hits con las lecturas directas del tablero 14x14.')
