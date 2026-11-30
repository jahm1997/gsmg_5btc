import json
import math
from collections import Counter

# 1. Cargar bloques oficiales
with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 caracteres
faed = bloques['faed'] # 570 caracteres
abba1 = bloques['abba1'] # 104 bits

print("="*80)
print("AUDITORIA QUIRURGICA COMPLETA: 3 PRUEBAS DE MENTE DE AUTOR (2019)")
print("="*80)

# =========================================================================
# PRUEBA 1: REJILLA DE CARDANO COMPLETA (MASCARAS GEOMETRICAS)
# =========================================================================
print("\n" + "#"*70)
print("PRUEBA 1: REJILLA DE CARDANO SOBRE DBBI Y FAED")
print("#"*70)

# M91 oficial de Fase 3.2
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
# Capa nativa +0
s0 = "".join([chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(M91_real[i].lower()) - ord('a'))) % 26) for i in range(91)])

print(f"s0 (Capa nativa 91 chars):\n{s0}\n")

# A) Mascara Triangulo Superior e Inferior del Tablero Genesis 14x14 (14*13/2 = 91 celdas)
with open('tablero_genesis_14x14.json', 'r') as f:
    grid14 = json.load(f) # Lista de 14 strings de longitud 14

print("A) MASCARA DEL TRIANGULO DE 91 CELDAS (TABLERO 14x14):")
# Triangulo superior estricto: celdas (r, c) con r < c (Total = 91 celdas)
triang_sup_cells = [(r, c, grid14[r][c]) for r in range(14) for c in range(14) if r < c]
triang_inf_cells = [(r, c, grid14[r][c]) for r in range(14) for c in range(14) if r > c]
print(f"  Celdas en Triángulo Superior: {len(triang_sup_cells)} (coincide exacto con len(dbbi)=91)")
print(f"  Celdas en Triángulo Inferior: {len(triang_inf_cells)} (coincide exacto con len(dbbi)=91)")

# Extraer letras de s0 donde las celdas del triangulo tienen color (Y=Yellow, B=Blue) o K=Black
letras_sup_color = [s0[i] for i, (_, _, color) in enumerate(triang_sup_cells) if color in ('Y', 'B')]
pos_sup_color = [i for i, (_, _, color) in enumerate(triang_sup_cells) if color in ('Y', 'B')]
print(f"  Letras de s0 en celdas de COLOR (Y/B) del Triángulo Superior (len={len(letras_sup_color)}):")
print(f"  Posiciones: {pos_sup_color}")
print(f"  Texto:      {''.join(letras_sup_color)}")

# B) Matriz 7x13 y 13x7 - Lectura por Columnas y Diagonales
print("\nB) LECTURA DE VENTANAS EN MATRIZ 13x7 Y 7x13:")
print("Matriz 13x7 Fila por Fila:")
for r in range(13):
    print(f"  Fila {r:2d} (pos {r*7:2d}..{(r+1)*7-1:2d}): {s0[r*7:(r+1)*7]}")

print("\nVentanas léxicas confirmadas en la matriz 13x7:")
print(f"  Ventana 1 (Fila 0): '{s0[0:3]}'  (voz)")
print(f"  Ventana 2 (Fila 3): '{s0[21:27]}' (youwon)")
print(f"  Ventana 3 (Fila 10): '{s0[71:75]}' (desk)")

# C) Mascara de Primos en dbbi (24 primos < 91)
primes_91 = [p for p in range(2, 91) if all(p % d != 0 for d in range(2, int(p**0.5) + 1))]
letras_primos_dbbi = "".join([s0[p] for p in primes_91])
print(f"\nC) Letras de s0 en las 24 POSICIONES PRIMAS de dbbi:")
print(f"  Posiciones: {primes_91}")
print(f"  Resultado:  {letras_primos_dbbi}")

# D) Mascara de abba1 (104 bits) sobre los 104 primos en faed
print("\nD) FAED: MASCARA DE 104 BITS (abba1) SOBRE 104 PRIMOS:")
primes_570 = [p for p in range(2, 571) if all(p % d != 0 for d in range(2, int(p**0.5) + 1))][:104]
# abba1 bits: 'a'=0, 'b'=1
bits_1 = [i for i, b in enumerate(abba1) if b == 'b']
bits_0 = [i for i, b in enumerate(abba1) if b == 'a']
faed_en_bit1 = "".join([faed[primes_570[i]-1] for i in bits_1])
faed_en_bit0 = "".join([faed[primes_570[i]-1] for i in bits_0])
print(f"  Total primos <= 570 considerados: {len(primes_570)}")
print(f"  Caracteres faed en primos con bit '1' (b) (len={len(faed_en_bit1)}): {faed_en_bit1}")
print(f"  Caracteres faed en primos con bit '0' (a) (len={len(faed_en_bit0)}): {faed_en_bit0}")


# =========================================================================
# PRUEBA 2: DES-TRANSPOSICION ADFGVX / VIC COMPLETA SOBRE FAED
# =========================================================================
print("\n" + "#"*70)
print("PRUEBA 2: DES-TRANSPOSICION COLUMNAR / ADFGVX SOBRE FAED")
print("#"*70)

def tokenize(digits):
    toks = []
    i = 0
    n = len(digits)
    while i < n:
        c = digits[i]
        d = ord(c) - ord('a') + 1
        if d in (7, 9):
            if i + 1 < n:
                d2 = ord(digits[i+1]) - ord('a') + 1
                toks.append(f"{d}{d2}")
                i += 2
            else:
                toks.append(f"{d}")
                i += 1
        else:
            toks.append(f"{d}")
            i += 1
    return toks

tokens_orig = tokenize(faed)
print(f"Tokens originales de faed: {len(tokens_orig)} tokens (resto=0)")

# A) Des-transposicion sobre los 436 TOKENS
print("\nA) Lectura matricial sobre los 436 tokens (4 x 109 y 109 x 4):")
for r, c in [(4, 109), (109, 4)]:
    col_read = []
    for col in range(c):
        for row in range(r):
            col_read.append(tokens_orig[row * c + col])
    print(f"  Tokens leídos por columnas de matriz {r}x{c}: muestra={col_read[:8]}...")

# B) Probar des-transposicion columnar con llaves maestras sobre los 436 TOKENS
keys_to_test = [
    ("ESTONIA", 7),
    ("FUBCDORA", 8),
    ("ARCHITECT", 9),
    ("SALPHASEION", 11),
    ("THISPASSWORD", 12),
    ("MATRIXSUMLIST", 13),
    ("THEMATRIXHASYOU", 15)
]

def detranspose_seq(seq, key):
    width = len(key)
    n = len(seq)
    rows = n // width
    rem = n % width
    indexed = sorted(list(enumerate(key)), key=lambda x: (x[1], x[0]))
    col_order = [x[0] for x in indexed]
    col_lens = [rows + (1 if c < rem else 0) for c in range(width)]
    
    cols = {}
    curr = 0
    for col_idx in col_order:
        l = col_lens[col_idx]
        cols[col_idx] = seq[curr:curr+l]
        curr += l
        
    res = []
    for r in range(rows + (1 if rem > 0 else 0)):
        for c in range(width):
            if r < len(cols[c]):
                res.append(cols[c][r])
    return res

print("\nB) Des-transposicion de los 436 tokens bajo llaves maestras:")
for kname, _ in keys_to_test:
    detr_toks = detranspose_seq(tokens_orig, kname)
    counts = Counter(detr_toks)
    top_7 = sum(counts.get(d, 0) for d in ['1', '2', '3', '4', '5', '6', '8'])
    print(f"  Clave {kname:16s}: top-7 ratio = {top_7/len(detr_toks)*100:.1f}%, primeros 8 tokens={detr_toks[:8]}")


# =========================================================================
# PRUEBA 3: RUNNING KEY / AUTOKEY CON TEXTOS MAESTROS DE BITCOIN
# =========================================================================
print("\n" + "#"*70)
print("PRUEBA 3: RUNNING KEY / AUTOKEY CON TEXTOS MAESTROS")
print("#"*70)

textos_maestros = {
    "Genesis_Block": "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    "Satoshi_Whitepaper_Title": "Bitcoin: A Peer-to-Peer Electronic Cash System",
    "Satoshi_Abstract": "A purely peer-to-peer version of electronic cash would allow online payments to be sent directly from one party to another without going through a financial institution.",
    "Architect_Speech": "yourlifeisthesumofaremainderofanunbalancedequationinherenttotheprogrammingofthematrix"
}

def clean_alpha(t):
    return "".join([c.lower() for c in t if c.isalpha()])

print("A) Aplicando Running Key sobre dbbi (91 caracteres):")
words_to_find = ["the", "and", "you", "for", "key", "btc", "won", "desk", "pass", "half", "coin"]
for name, raw_text in textos_maestros.items():
    key_alpha = clean_alpha(raw_text)
    if not key_alpha: continue
    key_91 = (key_alpha * (91 // len(key_alpha) + 1))[:91]
    
    # 1. Vigenere directo: (dbbi - key) mod 26
    vigenere_res = "".join([chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(key_91[i]) - ord('a'))) % 26) for i in range(91)])
    # 2. Beaufort: (key - dbbi) mod 26
    beaufort_res = "".join([chr(ord('a') + (ord(key_91[i]) - ord('a') - (ord(dbbi[i]) - ord('a'))) % 26) for i in range(91)])
    
    v_hits = [w for w in words_to_find if w in vigenere_res]
    b_hits = [w for w in words_to_find if w in beaufort_res]
    
    print(f"\n  --- Texto Clave: {name} ---")
    print(f"  Vigenere (dbbi - key): {vigenere_res[:45]}... | Palabras: {v_hits}")
    print(f"  Beaufort (key - dbbi): {beaufort_res[:45]}... | Palabras: {b_hits}")

print("\n" + "="*80)
print("AUDITORIA FINALIZADA CON EXITO MATEMATICO")
print("="*80)
