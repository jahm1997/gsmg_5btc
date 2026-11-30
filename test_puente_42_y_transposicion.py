import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EVALUACION DEL PUENTE DE 42 CARACTERES Y TRANSPOSICION EN RETICULA 13x7")
print("=" * 80)

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. Cargar candados
candados = {}
for fname, cname in [('ct_p32_trailing.txt', 'p32_trailing'), 
                     ('ct_salphaseion.txt', 'salph_inner'), 
                     ('ct_cosmic.txt', 'ct_cosmic')]:
    fpath = os.path.join(base_dir, fname)
    if os.path.exists(fpath):
        with open(fpath, 'rb') as f:
            candados[cname] = base64.b64decode(f.read().strip())
        print(f"Candado {cname}: cargado ({len(candados[cname])} bytes)")

# Orden SECP256K1
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Oraculo Multicriterio Completo
def test_candidate_on_lock(pwd, candado_bytes, cname):
    salt = candado_bytes[8:16]
    ciphertext = candado_bytes[16:]
    pwd_bytes = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    
    for hname in ['sha256', 'md5', 'sha1', 'sha512']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                
                # Criterio A: Dos claves crudas SECP256K1 (64 bytes exactos)
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("CRITERIO_A_DOS_CLAVES_CRUDAS", hname, pt_clean)
                
                # Criterio B: Texto legible ASCII (>= 75%)
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                    return ("CRITERIO_B_TEXTO_ASCII", hname, pt_clean)
                
                # Criterio C: WIF o Hexadecimal
                if len(pt_clean) in (64, 51, 52):
                    try:
                        s_txt = pt_clean.decode('ascii')
                        if all(c in '0123456789abcdefABCDEF' for c in s_txt) or s_txt.startswith(('5', 'K', 'L')):
                            return ("CRITERIO_C_HEX_O_WIF", hname, pt_clean)
                    except:
                        pass
        except Exception:
            pass
            
    # Probar si pwd es clave cruda de 32 bytes con AES directo
    if isinstance(pwd_bytes, bytes) and len(pwd_bytes) == 32:
        try:
            cipher = AES.new(pwd_bytes, AES.MODE_CBC, salt * 2)
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                if len(pt_clean) == 64:
                    return ("CRITERIO_RAW32_DOS_CLAVES", "raw-aes", pt_clean)
        except Exception:
            pass

    return None

hits_totales = []

def probar_en_todos_los_candados(candidato, etiqueta):
    for cname, cdata in candados.items():
        res = test_candidate_on_lock(candidato, cdata, cname)
        if res:
            crit, kdf, pt = res
            hit_info = {
                'candado': cname,
                'candidato': str(candidato)[:100],
                'etiqueta': etiqueta,
                'criterio': crit,
                'kdf': kdf,
                'pt': pt
            }
            print(f"\n[!!!] ¡HIT DETECTADO EN {cname}! Criterio: {crit} | KDF: {kdf}")
            print(f"Candidato: {candidato}")
            print(f"Plaintext (hex): {pt.hex()}")
            try:
                print(f"Plaintext (ascii): {pt.decode('ascii')}")
            except:
                pass
            hits_totales.append(hit_info)
            return True
    return False

# Construccion de s0
s0 = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
assert len(s0) == 91

# Matriz 13x7
grid_13x7 = [s0[r*7 : (r+1)*7] for r in range(13)]

# ==============================================================================
# PARTE 1: EL PUENTE DE 42 CARACTERES (FILAS 4..9)
# ==============================================================================
print("\n" + "=" * 60)
print("PARTE 1: EVALUANDO EL PUENTE DE 42 CARACTERES DIRECTO Y DERIVACIONES")
print("=" * 60)

# Segmentos del puente
p42 = "".join(grid_13x7[4:10]) # Filas 4, 5, 6, 7, 8, 9 (42 letras exactas)
p43 = "x" + p42               # Con el separador 'x' de Fila 3
p44 = "x" + p42 + "y"          # Con 'x' y la 'y' previa a DESK
p42_con_desk = p42 + "desk"
p42_con_youwon = "youwon" + p42

candidatos_parte1 = [
    p42,
    p43,
    p44,
    p42_con_desk,
    p42_con_youwon,
    f"youwon {p42} desk",
    f"youwon\n{p42}\ndesk",
    p42.upper(),
    p43.upper(),
    p44.upper()
]

# Hashes sha256
for c in list(candidatos_parte1):
    c_b = c.encode('utf-8')
    candidatos_parte1.append(hashlib.sha256(c_b).hexdigest())
    candidatos_parte1.append(hashlib.sha256(c_b).digest())
    candidatos_parte1.append(hashlib.sha256(hashlib.sha256(c_b).digest()).digest())

print(f"Total candidatos generados en Parte 1: {len(candidatos_parte1)}")
p1_hits = 0
for cand in candidatos_parte1:
    if probar_en_todos_los_candados(cand, "Parte 1: Puente 42 directo"):
        p1_hits += 1
        break

print(f"Parte 1 concluida. Hits: {p1_hits}")

# ==============================================================================
# PARTE 2: TRANSPOSICION EN RETICULA 13x7
# ==============================================================================
print("\n" + "=" * 60)
print("PARTE 2: TRANSPOSICION COLUMNAR Y LECTURA VERTICAL")
print("=" * 60)

candidatos_parte2 = []

# 1. Transposicion columnar de las 6 filas del puente (6 filas x 7 columnas = 42 caracteres)
# Filas 4..9:
# F4: c p k w g b n
# F5: a x d g j g d
# F6: u n n v m p a
# F7: b t a f p a a
# F8: x m j y l z b
# F9: u w e r d n x
filas_puente = grid_13x7[4:10]
cols_puente = []
for col_idx in range(7):
    col_str = "".join(filas_puente[row_idx][col_idx] for row_idx in range(6))
    cols_puente.append(col_str)

print("Columnas del puente de 42 caracteres (7 columnas de 6 letras):")
for idx, c in enumerate(cols_puente):
    print(f"  Columna {idx}: {c}")

p42_col_normal = "".join(cols_puente)
p42_col_inversa = "".join(cols_puente[::-1])
p42_col_rev_each = "".join(c[::-1] for c in cols_puente)

candidatos_parte2.extend([
    p42_col_normal,
    p42_col_inversa,
    p42_col_rev_each,
    p42_col_normal.upper(),
    p42_col_inversa.upper()
])

# 2. Transposicion columnar de la matriz completa 13x7 (91 caracteres)
cols_91 = []
for col_idx in range(7):
    col_str = "".join(grid_13x7[row_idx][col_idx] for row_idx in range(13))
    cols_91.append(col_str)

print("\nColumnas de la matriz completa 13x7 (7 columnas de 13 letras):")
for idx, c in enumerate(cols_91):
    print(f"  Columna {idx}: {c}")

s91_col_normal = "".join(cols_91)
s91_col_inversa = "".join(cols_91[::-1])
s91_col_rev_each = "".join(c[::-1] for c in cols_91)

candidatos_parte2.extend([
    s91_col_normal,
    s91_col_inversa,
    s91_col_rev_each,
    s91_col_normal.upper(),
    s91_col_inversa.upper()
])

# 3. Lectura alternada (Boustrophedon / Serpiente vertical)
serpiente_puente = []
for idx, c in enumerate(cols_puente):
    serpiente_puente.append(c if idx % 2 == 0 else c[::-1])
candidatos_parte2.append("".join(serpiente_puente))

serpiente_91 = []
for idx, c in enumerate(cols_91):
    serpiente_91.append(c if idx % 2 == 0 else c[::-1])
candidatos_parte2.append("".join(serpiente_91))

# Hashes para todos los candidatos transpuestos
for c in list(candidatos_parte2):
    if isinstance(c, str):
        c_b = c.encode('utf-8')
        candidatos_parte2.append(hashlib.sha256(c_b).hexdigest())
        candidatos_parte2.append(hashlib.sha256(c_b).digest())

print(f"\nTotal candidatos generados en Parte 2: {len(candidatos_parte2)}")
p2_hits = 0
for cand in candidatos_parte2:
    if probar_en_todos_los_candados(cand, "Parte 2: Transposicion columnar"):
        p2_hits += 1
        break

print(f"Parte 2 concluida. Hits: {p2_hits}")

# ==============================================================================
# BALANCE FINAL
# ==============================================================================
print("\n" + "=" * 80)
print(f"BALANCE DE LA AUDITORIA: {len(hits_totales)} HITS TOTALES")
print("=" * 80)
if hits_totales:
    for h in hits_totales:
        print(f"-> Candado: {h['candado']} | Criterio: {h['criterio']} | KDF: {h['kdf']}")
        print(f"   Etiqueta: {h['etiqueta']}")
        print(f"   Candidato: {h['candidato']}")
else:
    print("Ninguna de las transposiciones directas abrió los candados en esta evaluación.")

