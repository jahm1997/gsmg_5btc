import json
import math
from collections import Counter

# Cargar bloques oficiales
with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 caracteres
faed = bloques['faed'] # 570 caracteres

print(f"=== DATOS OFICIALES CARGADOS ===")
print(f"dbbi: len={len(dbbi)}")
print(f"faed: len={len(faed)}")

# Texto M91 oficial de Fase 3.2
M91 = "INCASEYOUMANAGETOCRACKTHISTHEFIRSTPARTOFTHECIPHERISSOWASASYOUYOUTHINKITISANDITISNOTLIVELONGF"
if len(M91) < 91:
    M91 = M91.ljust(91, 'A')
M91 = M91[:91]

# -------------------------------------------------------------------------
# PRUEBA 1: REJILLA DE CARDANO (ESTEGANOGRAFIA ESPACIAL 2D / MASCARA)
# -------------------------------------------------------------------------
print("\n" + "="*60)
print("PRUEBA 1: REJILLA DE CARDANO SOBRE DBBI Y FAED")
print("="*60)

# En dbbi, analicemos la capa nativa +0 (dbbi[i] - M91[i]) % 26
# Mapeo a..i -> 0..8
alpha = "abcdefghijklmnopqrstuvwxyz"
dbbi_nums = [ord(c) - ord('a') for c in dbbi]
m91_nums = [ord(c.lower()) - ord('a') for c in M91]

# diff[i] = (dbbi_nums[i] - m91_nums[i]) % 26
diff = [(d - m) % 26 for d, m in zip(dbbi_nums, m91_nums)]
diff_str = "".join([chr(ord('a') + x) for x in diff])

print(f"\ndbbi - M91 (capa nativa mod 26 completa):")
print(diff_str)

# Deteccion de ventanas en capa +0 (donde diff cae en 0..8 nativo)
in_native_0_8 = [i for i, x in enumerate(diff) if x < 9]
print(f"\nPosiciones donde diff cae nativamente en 0..8 (a..i) [Total: {len(in_native_0_8)}/91]:")
native_chars = "".join([diff_str[i] for i in in_native_0_8])
print(f"Posiciones: {in_native_0_8}")
print(f"Caracteres nativos: {native_chars}")

# Comprobar mascaras conocidas sobre dbbi (13x7 o 7x13)
print("\n--- Estructura Matricial 7x13 y 13x7 de dbbi ---")
for r, c in [(7, 13), (13, 7)]:
    print(f"\nMatriz {r} filas x {c} columnas de la capa nativa (+0):")
    for row in range(r):
        row_str = "".join([diff_str[row * c + col] for col in range(c)])
        print(f"Fila {row:2d}: {row_str}")

# Mascara de numeros primos en dbbi (posiciones primas 2, 3, 5, 7, 11, ...)
primes_91 = [p for p in range(2, 91) if all(p % d != 0 for d in range(2, int(p**0.5) + 1))]
print(f"\nCaracteres en posiciones PRIMAS de dbbi (Total: {len(primes_91)} primos):")
prime_chars_dbbi = "".join([diff_str[p] for p in primes_91])
print(prime_chars_dbbi)

# Mascara de abba1 (104 bits) sobre los primeros 104 primos en faed
print("\n--- Mascara de 104 Primes / abba1 sobre faed ---")
primes_570 = [p for p in range(2, 571) if all(p % d != 0 for d in range(2, int(p**0.5) + 1))]
print(f"Cantidad de primos <= 570: {len(primes_570)}")
if len(primes_570) >= 104:
    primes_104 = primes_570[:104]
    # abba1 de bloques_salphaseion
    abba1 = bloques.get('abba1', '')
    print(f"Longitud de abba1: {len(abba1)}")
    # Extraer caracteres de faed en las posiciones de los 104 primos
    faed_primes_chars = "".join([faed[p-1] for p in primes_104]) # index 0-based
    print(f"faed en las 104 posiciones primas (raw a..i):")
    print(faed_primes_chars[:60] + "...")
    
    # Filtrar solo donde abba1 tiene 'b' (bit 1) o 'a' (bit 0)
    if len(abba1) == 104:
        bits_1 = [i for i, b in enumerate(abba1) if b == 'b']
        bits_0 = [i for i, b in enumerate(abba1) if b == 'a']
        faed_b_chars = "".join([faed[primes_104[i]-1] for i in bits_1])
        print(f"faed en primos filtrados por bit 'b' de abba1 (len={len(faed_b_chars)}): {faed_b_chars}")

# -------------------------------------------------------------------------
# PRUEBA 2: TRANSPOSICION ADFGVX / VIC COLUMNAR SOBRE FAED
# -------------------------------------------------------------------------
print("\n" + "="*60)
print("PRUEBA 2: DES-TRANSPOSICION ADFGVX / COLUMNAR SOBRE FAED")
print("="*60)

# Divisores exactos de 570:
divs_570 = [d for d in range(2, 570) if 570 % d == 0]
print(f"Divisores de 570 (posibles anchos de matriz): {divs_570}")

# Tokenizador canonico (escapes 'g'=7 y 'i'=9)
def tokenize_faed(digits_str):
    tokens = []
    i = 0
    n = len(digits_str)
    while i < n:
        c = digits_str[i]
        d = ord(c) - ord('a') + 1 # 1..9
        if d in (7, 9):
            if i + 1 < n:
                d2 = ord(digits_str[i+1]) - ord('a') + 1
                tokens.append(f"{d}{d2}")
                i += 2
            else:
                tokens.append(f"{d}")
                i += 1
        else:
            tokens.append(f"{d}")
            i += 1
    return tokens

# Llaves maestras conocidas del autor para permutacion columnar
candidate_keys = [
    "THEMATRIXHASYOU",  # 15
    "THISPASSWORD",    # 12
    "MATRIXSUMLIST",   # 13
    "SALPHASEION",     # 11
    "ESTONIA",         # 7
    "FUBCDORA",        # 8
    "YELLOWBLUE",      # 10
    "AUTHOR",          # 6
    "ARCHITECT"        # 9
]

def get_col_order(key):
    # Devuelve el orden de lectura de columnas segun orden alfabetico de la clave
    indexed = sorted(list(enumerate(key)), key=lambda x: (x[1], x[0]))
    # indexed da (col_orig, char) ordenados
    return [col_orig for col_orig, char in indexed]

def detranspose_columnar(text, key):
    width = len(key)
    rows = len(text) // width
    remainder = len(text) % width
    col_order = get_col_order(key)
    
    # Longitud de cada columna
    col_lens = [rows + (1 if c < remainder else 0) for c in range(width)]
    
    # Cortar texto en columnas segun col_order
    cols = {}
    curr = 0
    for col_idx in col_order:
        l = col_lens[col_idx]
        cols[col_idx] = text[curr:curr+l]
        curr += l
        
    # Reconstruir fila por fila
    result = []
    for r in range(rows + (1 if remainder > 0 else 0)):
        for c in range(width):
            if r < len(cols[c]):
                result.append(cols[c][r])
    return "".join(result)

print("\nProbando des-transposicion columnar sobre los 570 digitos de faed:")
for k in candidate_keys:
    detr = detranspose_columnar(faed, k)
    toks = tokenize_faed(detr)
    # Calculo rapido de IC sobre los tokens
    counts = Counter(toks)
    N = len(toks)
    ic = sum(c*(c-1) for c in counts.values()) / (N*(N-1)) if N > 1 else 0
    print(f"Key={k:16s} (w={len(k):2d}): {len(toks)} tokens, IC={ic:.5f}, Muestra={detr[:20]}...")

# -------------------------------------------------------------------------
# PRUEBA 3: RUNNING KEY / AUTOKEY CON TEXTOS INTERNOS Y BITCOIN GENESIS
# -------------------------------------------------------------------------
print("\n" + "="*60)
print("PRUEBA 3: RUNNING KEY / BEAUFORT CON TEXTOS MAESTROS")
print("="*60)

running_keys = {
    "Bitcoin_Genesis": "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    "Satoshi_Title": "Bitcoin: A Peer-to-Peer Electronic Cash System",
    "Architect_Lead": "yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthematrix",
    "M91_Full": M91,
    "Salphaseion_rep": "salphaseion" * 10
}

# Limpiar solo letras a-z
for name, raw_k in running_keys.items():
    k_clean = "".join([c.lower() for c in raw_k if c.isalpha()])
    # Evaluar contra dbbi (91 chars)
    k_fit = (k_clean * (91 // len(k_clean) + 1))[:91]
    
    # Vigenere: (dbbi - k) % 26
    pt_vig = "".join([chr(ord('a') + (dbbi_nums[i] - (ord(k_fit[i]) - ord('a'))) % 26) for i in range(91)])
    # Beaufort: (k - dbbi) % 26
    pt_beau = "".join([chr(ord('a') + ((ord(k_fit[i]) - ord('a')) - dbbi_nums[i]) % 26) for i in range(91)])
    
    print(f"\n--- Running Key: {name} ---")
    print(f"Vigenere (dbbi - key): {pt_vig[:45]}...")
    print(f"Beaufort (key - dbbi): {pt_beau[:45]}...")

print("\n" + "="*60)
print("EJECUCION COMPLETADA")
print("="*60)

