# Experimento 435: Hipotesis 1 - Alineacion dinamica y decodificacion de nombres objetivo desde dbbi
import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EXP 435: DECODIFICACION DE NOMBRES Y ALINEACION DINAMICA EN DBBI")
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

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Nombres de ingredientes candidatos a ser codificados por dbbi
target_names = [
    b"yellowblueprimes",
    b"yellowblue",
    b"primes",
    b"theseedisplanted",
    b"thewarning",
    b"inner",
    b"salphinner"
]

m_1_9 = {chr(ord('a') + i): str(i+1) for i in range(9)}
dbbi_digs = ''.join(m_1_9[c] for c in dbbi)

candidatos = set()

# Para cada nombre objetivo, obtener sus digitos decimales segun la regla de SalPhaseIon:
# bytes -> int -> decimal string
for tname in target_names:
    t_int = int.from_bytes(tname, 'big')
    t_dec = str(t_int)
    print(f"Target '{tname.decode()}': {len(t_dec)} digitos")
    
    # Comprobar si t_dec es subsecuencia exacta de dbbi_digs
    it = iter(dbbi_digs)
    is_sub = all(ch in it for ch in t_dec)
    print(f"  ¿Es subsecuencia exacta de dbbi_digs? {is_sub}")

# Comprobar variantes de reglas de 'zeroed out' / transformacion sobre dbbi:
# Regla 1: Cada letra prima {b, c, e, g} reemplazada por su valor decimal, no-primos a 0
# Regla 2: Letras no-primas eliminadas
# Regla 3: Letras 'a' (las 3 de dbbi) convertidas en 0
reglas = [
    ("PRIMOS_SOLOS", ''.join(c for c in dbbi if c in 'bceg')),
    ("NO_PRIMOS_A_CERO", ''.join(m_1_9[c] if c in 'bceg' else '0' for c in dbbi)),
    ("A_COMO_CERO", ''.join('0' if c == 'a' else m_1_9[c] for c in dbbi)),
    ("DEL_PRIMOS", ''.join(c for c in dbbi if c not in 'bceg')),
    ("SOLO_DIGRAFOS_BE", ''.join('0' if dbbi[i:i+2] == 'be' else m_1_9[c] for i, c in enumerate(dbbi)))
]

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
        except Exception:
            pass
    return None

for r_name, r_str in reglas:
    # Decodificar si tiene digitos
    digs = ''.join(c if c in '0123456789' else m_1_9.get(c, '') for c in r_str)
    if digs:
        try:
            n = int(digs)
            h = hex(n)[2:]
            if len(h) % 2 != 0: h = '0' + h
            b = bytes.fromhex(h)
            candidatos.add(b)
            candidatos.add(h)
            candidatos.add(digs)
            candidatos.add(hashlib.sha256(b).hexdigest())
            candidatos.add(hashlib.sha256(digs.encode('ascii')).hexdigest())
            try:
                txt = b.decode('ascii')
                candidatos.add(txt)
                candidatos.add(hashlib.sha256(txt.encode('ascii')).hexdigest())
            except:
                pass
        except:
            pass

print(f"Total candidatos evaluados en decodificacion de dbbi: {len(candidatos)}")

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

