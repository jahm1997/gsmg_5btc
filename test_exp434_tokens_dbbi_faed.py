# Experimento 434: Hipotesis 2 - Acoplamiento a nivel de Tokens entre dbbi (63 tokens) y faed (436 tokens)
import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EXP 434: ACOPLAMIENTO DE TOKENS DBBI (63) <---> FAED (436)")
print("=" * 80)

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

candados = {}
for fname, cname in [('ct_p32_trailing.txt', 'p32_trailing'), 
                     ('ct_salphaseion.txt', 'salph_inner'), 
                     ('ct_cosmic.txt', 'ct_cosmic')]:
    fpath = os.path.join(base_dir, fname)
    if os.path.exists(fpath):
        with open(fpath, 'rb') as f:
            candados[cname] = base64.b64decode(f.read().strip())

with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    import json
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Tokenizador de dbbi con escapes 'b' y 'e'
def tokenize_dbbi(s):
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ('b', 'e') and i + 1 < len(s):
            tokens.append(s[i:i+2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens

# Tokenizador de faed con escapes 'g' y 'i'
def tokenize_faed(s):
    tokens = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in ('g', 'i') and i + 1 < len(s):
            tokens.append(s[i:i+2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    return tokens

tokens_dbbi = tokenize_dbbi(dbbi)
tokens_faed = tokenize_faed(faed)

print(f"Tokens dbbi: {len(tokens_dbbi)} (esperado 63)")
print(f"Tokens faed: {len(tokens_faed)} (esperado 436)")

# Mapear cada token unico a un entero
unique_dbbi = sorted(list(set(tokens_dbbi)))
map_dbbi = {t: i for i, t in enumerate(unique_dbbi)}
ints_dbbi = [map_dbbi[t] for t in tokens_dbbi]

unique_faed = sorted(list(set(tokens_faed)))
map_faed = {t: i for i, t in enumerate(unique_faed)}
ints_faed = [map_faed[t] for t in tokens_faed]

def test_password(pwd_input, candado_bytes, cname):
    salt = candado_bytes[8:16]
    ciphertext = candado_bytes[16:]
    pwd_bytes = pwd_input.encode('utf-8') if isinstance(pwd_input, str) else pwd_input
    
    for hname in ['sha256', 'md5', 'sha1', 'sha512']:
        try:
            d = b''
            d_i = b''
            while len(d) < 48:
                h = hashlib.new(hname)
                h.update(d_i + pwd_bytes + salt)
                d_i = h.digest()
                d += d_i
            cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("CRITERIO_A_SECP256K1", hname, pt_clean)
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                    return ("CRITERIO_B_ASCII", hname, pt_clean)
        except Exception:
            pass
            
    if isinstance(pwd_bytes, bytes) and len(pwd_bytes) == 32:
        try:
            cipher = AES.new(pwd_bytes, AES.MODE_CBC, salt * 2)
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                if len(pt_clean) == 64:
                    return ("CRITERIO_RAW_SECP256K1", "raw", pt_clean)
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                    return ("CRITERIO_RAW_ASCII", "raw", pt_clean)
        except Exception:
            pass
    return None

candidatos = set()

# 1. Operacion modular de tokens: (faed[i] - dbbi[i % 63]) mod 25
# unique_faed tiene 25 simbolos exactos
diff_tokens_1 = [(ints_faed[i] - ints_dbbi[i % len(ints_dbbi)]) % 25 for i in range(len(ints_faed))]
diff_tokens_2 = [(ints_faed[i] + ints_dbbi[i % len(ints_dbbi)]) % 25 for i in range(len(ints_faed))]

# Convertir a letras A..Y
alpha_25 = "abcdefghijklmnopqrstuvwxy" # 25 letras sin Z
str_diff_1 = ''.join(alpha_25[v] for v in diff_tokens_1)
str_diff_2 = ''.join(alpha_25[v] for v in diff_tokens_2)

candidatos.add(str_diff_1)
candidatos.add(str_diff_2)
candidatos.add(hashlib.sha256(str_diff_1.encode('ascii')).hexdigest())
candidatos.add(hashlib.sha256(str_diff_2.encode('ascii')).hexdigest())

# 2. Transposicion de faed usando los 63 tokens de dbbi como orden de columnas
# Matriz 63 columnas x 7 filas (441 celdas, 436 tokens + 5 de padding)
# Ordenar columnas por el valor de ints_dbbi
sorted_cols = sorted(range(len(ints_dbbi)), key=lambda k: ints_dbbi[k])

grid_rows = 7
padded_tokens = ints_faed + [0] * (63 * grid_rows - len(ints_faed))
col_read = []
for c in sorted_cols:
    for r in range(grid_rows):
        col_read.append(padded_tokens[r * 63 + c])

str_col_read = ''.join(alpha_25[v % 25] for v in col_read[:len(ints_faed)])
candidatos.add(str_col_read)
candidatos.add(hashlib.sha256(str_col_read.encode('ascii')).hexdigest())

# 3. Residuo de 436 mod 63 = 58 tokens
# Los ultimos 58 tokens de faed solos
tail_58 = ''.join(alpha_25[v % 25] for v in ints_faed[-58:])
candidatos.add(tail_58)
candidatos.add(hashlib.sha256(tail_58.encode('ascii')).hexdigest())

# Los primeros 58 tokens
head_58 = ''.join(alpha_25[v % 25] for v in ints_faed[:58])
candidatos.add(head_58)
candidatos.add(hashlib.sha256(head_58.encode('ascii')).hexdigest())

print(f"Total candidatos generados en token-coupling: {len(candidatos)}")

evals = 0
hits = 0
for cand in candidatos:
    for cname, cdata in candados.items():
        evals += 1
        res = test_password(cand, cdata, cname)
        if res:
            crit, kdf, pt = res
            print(f"\n[!!!] HIT EN {cname}! Criterio: {crit} | KDF: {kdf}")
            print(f"Candidato: {str(cand)[:100]}")
            hits += 1

print(f"Operaciones evaluadas: {evals}")
print(f"Candados abiertos: {hits}")

