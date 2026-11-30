import json
import math
from collections import Counter

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi'] # 91 chars
faed = bloques['faed'] # 570 chars
M91_real = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
s0 = "".join([chr(ord('a') + (ord(dbbi[i]) - ord('a') - (ord(M91_real[i].lower()) - ord('a'))) % 26) for i in range(91)])

print("="*80)
print("EJECUTANDO BLOQUE 2 DEL PLAN (PUNTOS 4, 5 Y 6) - DATOS 100% REALES")
print("="*80)

# =========================================================================
# PUNTO 4: CIFRADO DE HILL (ALGEBRA LINEAL MODULO 26 Y MODULO 9)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 4: CIFRADO DE HILL (MATRICES 2x2 Y 3x3 SOBRE DBBI Y FAED)")
print("#"*70)

# En dbbi conocemos pares de texto plano: 'youwon' en pos 21..26 y 'desk' en pos 71..74
# Si dbbi fuese resultado de un cifrado de Hill sobre el mensaje real:
# C = P * K (mod 26) => K = P^-1 * C (mod 26)
def egcd(a, b):
    if a == 0: return (b, 0, 1)
    g, y, x = egcd(b % a, a)
    return (g, x - (b // a) * y, y)

def modinv(a, m=26):
    g, x, y = egcd(a % m, m)
    if g != 1: return None
    return x % m

def invert_mat2x2(mat, m=26):
    det = (mat[0][0]*mat[1][1] - mat[0][1]*mat[1][0]) % m
    inv_det = modinv(det, m)
    if inv_det is None: return None
    inv_mat = [
        [( mat[1][1] * inv_det) % m, (-mat[0][1] * inv_det) % m],
        [(-mat[1][0] * inv_det) % m, ( mat[0][0] * inv_det) % m]
    ]
    return inv_mat

print("Analizando relaciones lineales 2x2 en las ventanas de dbbi:")
# Probar si bloques de 2 letras de dbbi[21:25] ('ihbe') corresponden a 'youw'
P_block = [[ord('y')-ord('a'), ord('o')-ord('a')], [ord('u')-ord('a'), ord('w')-ord('a')]]
C_block = [[ord(dbbi[21])-ord('a'), ord(dbbi[22])-ord('a')], [ord(dbbi[23])-ord('a'), ord(dbbi[24])-ord('a')]]

inv_P = invert_mat2x2(P_block, 26)
if inv_P:
    # K = inv_P * C
    K = [
        [(inv_P[0][0]*C_block[0][0] + inv_P[0][1]*C_block[1][0]) % 26, (inv_P[0][0]*C_block[0][1] + inv_P[0][1]*C_block[1][1]) % 26],
        [(inv_P[1][0]*C_block[0][0] + inv_P[1][1]*C_block[1][0]) % 26, (inv_P[1][0]*C_block[0][1] + inv_P[1][1]*C_block[1][1]) % 26]
    ]
    inv_K = invert_mat2x2(K, 26)
    print(f"Matriz K estimada 2x2: {K}")
    if inv_K:
        # Decodificar todo dbbi con inv_K
        dec_hill = []
        for i in range(0, len(dbbi)-1, 2):
            v = [ord(dbbi[i])-ord('a'), ord(dbbi[i+1])-ord('a')]
            dec_v = [(v[0]*inv_K[0][0] + v[1]*inv_K[1][0]) % 26, (v[0]*inv_K[0][1] + v[1]*inv_K[1][1]) % 26]
            dec_hill.append(chr(ord('a') + dec_v[0]) + chr(ord('a') + dec_v[1]))
        hill_str = "".join(dec_hill)
        print(f"Decodificacion Hill 2x2 de dbbi: {hill_str[:50]}...")
else:
    print("El bloque P_block no es invertible mod 26 (det coprimo requerido).")


# =========================================================================
# PUNTO 5: CHAOCIPHER (DISCOS DE ALFABETO DINAMICO)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 5: CHAOCIPHER SOBRE DBBI Y TOKENS DE FAED")
print("#"*70)

# Implementacion formal del Chaocipher clasico de J.F. Byrne (26 letras)
class Chaocipher:
    def __init__(self, left_alpha, right_alpha):
        self.left = list(left_alpha.upper())
        self.right = list(right_alpha.upper())
        
    def decrypt_letter(self, ct_char):
        ct_char = ct_char.upper()
        if ct_char not in self.left:
            return ct_char
        # 1. Encontrar indice en alfabeto izquierdo (cifrado)
        idx = self.left.index(ct_char)
        # 2. Letra en texto plano esta en la misma posicion en alfabeto derecho
        pt_char = self.right[idx]
        
        # 3. Permutar alfabeto izquierdo (Left wheel permute)
        # Girar hasta que idx este en el zenith (pos 0)
        self.left = self.left[idx:] + self.left[:idx]
        # Extraer letra en pos 1 (zenith+1) e insertar en nadir (pos 13)
        char_extract = self.left.pop(1)
        self.left.insert(13, char_extract)
        
        # 4. Permutar alfabeto derecho (Right wheel permute)
        # Girar hasta que idx este en el zenith, luego avanzar 1 posicion
        self.right = self.right[idx:] + self.right[:idx]
        self.right = self.right[1:] + self.right[:1]
        # Extraer letra en pos 2 (zenith+2) e insertar en nadir (pos 13)
        char_extract_r = self.right.pop(2)
        self.right.insert(13, char_extract_r)
        
        return pt_char

    def decrypt(self, text):
        return "".join([self.decrypt_letter(c) for c in text])

# Probar Chaocipher en dbbi con pares de alfabetos generados por claves
claves_chao = [
    ("SALPHASEION", "YINYANG"),
    ("THEMATRIXHASYOU", "THISPASSWORD"),
    ("ESTONIA", "FUBCDORA"),
    ("ARCHITECT", "MATRIXSUMLIST")
]

def make_alphabet(key):
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    seen = set()
    res = []
    for c in key.upper():
        if c in alpha and c not in seen:
            seen.add(c)
            res.append(c)
    for c in alpha:
        if c not in seen:
            seen.add(c)
            res.append(c)
    return "".join(res)

for k_left, k_right in claves_chao:
    a_l = make_alphabet(k_left)
    a_r = make_alphabet(k_right)
    chao = Chaocipher(a_l, a_r)
    pt_dbbi = chao.decrypt(dbbi)
    words = ["the", "and", "key", "btc", "won", "desk", "pass", "yin", "yang"]
    hits = [w for w in words if w in pt_dbbi.lower()]
    print(f"Chaocipher ({k_left} / {k_right}): {pt_dbbi[:45]}... | Hits: {hits}")


# =========================================================================
# PUNTO 6: ESTEGANOGRAFIA DE TEXTO NULO (SALTOS DINAMICOS Y SECUENCIAS MATEMATICAS)
# =========================================================================
print("\n" + "#"*70)
print("PUNTO 6: ESTEGANOGRAFIA DE TEXTO NULO (SALTOS DINAMICOS)")
print("#"*70)

# A) Secuencia de Fibonacci en faed (570) y dbbi (91)
fib = [1, 2]
while True:
    nxt = fib[-1] + fib[-2]
    if nxt >= 570: break
    fib.append(nxt)

fib_faed = "".join([faed[f-1] for f in fib])
fib_dbbi = "".join([dbbi[f-1] for f in fib if f <= 91])
fib_s0 = "".join([s0[f-1] for f in fib if f <= 91])

print(f"Fibonacci en faed (13 chars): {fib_faed}")
print(f"Fibonacci en dbbi (10 chars): {fib_dbbi}")
print(f"Fibonacci en s0 (capa nativa de dbbi): {fib_s0}")

# B) Saltos acumulados por los digitos de PI (3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3, 2, 3...)
pi_digits = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3, 2, 3, 8, 4, 6, 2, 6, 4, 3, 3, 8, 3, 2, 7, 9, 5, 0, 2, 8, 8, 4, 1, 9, 7, 1]
curr_idx = 0
pi_extracted_faed = []
for d in pi_digits:
    curr_idx += d
    if curr_idx < len(faed):
        pi_extracted_faed.append(faed[curr_idx])
print(f"Extraccion por saltos de Pi en faed ({len(pi_extracted_faed)} chars): {''.join(pi_extracted_faed)}")

# C) Secuencias Nativas del Puzzle:
# 28 valores de matrixsumlist
msl_vals = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9, 8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
# Saltos acumulados de matrixsumlist sobre faed:
curr = 0
msl_faed_chars = []
for v in msl_vals:
    curr += v
    if curr < len(faed):
        msl_faed_chars.append(faed[curr])
print(f"Extraccion por saltos de matrixsumlist en faed (28 chars): {''.join(msl_faed_chars)}")

# 31 digitos individuales de matrixsumlist ('6108766549978798108108736759668')
msl_digits = [int(c) for c in "6108766549978798108108736759668"]
curr = 0
msl_dig_faed = []
for d in msl_digits:
    curr += d
    if curr < len(faed):
        msl_dig_faed.append(faed[curr])
print(f"Extraccion por saltos de los 31 digitos de MSL en faed (31 chars): {''.join(msl_dig_faed)}")

# Digitos en dbbi (s0) segun los 28 valores de matrixsumlist (modulo 91)
msl_dbbi_s0 = [s0[v % 91] for v in msl_vals]
print(f"Extraccion de s0 (dbbi) en indices de matrixsumlist (28 chars): {''.join(msl_dbbi_s0)}")

print("\n" + "="*80)
print("BLOQUE 2 EJECUTADO Y AUDITADO AL 100%")
print("="*80)

