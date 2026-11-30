# Experimento 433: Hipotesis 3 - Bacon de 5 bits en FAED (5 offsets, particiones primas y paridad) y mascaras XOR
import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EXP 433: CRIPTOANALISIS BACON MULTI-OFFSET Y MASCARAS BINARIAS EN FAED")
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

# Cargar faed y abba1
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    import json
    bloques = json.load(f)

faed = bloques['faed']
abba1 = bloques['abba1']
print(f"faed cargado: {len(faed)} chars")
print(f"abba1 cargado: {len(abba1)} chars")

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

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

# Definir particiones binarias de a..i
# Particion 1: Vocales {a, e, i} = 1, Consonantes {b, c, d, f, g, h} = 0 (Bacon clasico)
# Particion 2: Primos {b, c, e, g} = 1, Compuestos/Unidad {a, d, f, h, i} = 0
# Particion 3: Impares {a, c, e, g, i} = 1, Pares {b, d, f, h} = 0

particiones = [
    ("VOCALES", lambda c: 1 if c in 'aei' else 0),
    ("PRIMOS", lambda c: 1 if c in 'bceg' else 0),
    ("IMPARES", lambda c: 1 if c in 'acegi' else 0),
]

bacon_alphabet_24 = "abcdefghiklmnopqrstuwxyz" # Bacon clasico (I=J, U=V)
bacon_alphabet_26 = "abcdefghijklmnopqrstuvwxyz"

candidatos = set()

for part_name, part_fn in particiones:
    bits_totales = [part_fn(c) for c in faed]
    
    # Probar 5 offsets de inicio (0..4)
    for offset in range(5):
        bits_slice = bits_totales[offset:]
        num_blocks = len(bits_slice) // 5
        
        # 1. Decodificar como letras de 5 bits
        letras_24 = []
        letras_26 = []
        bytes_raw = []
        
        for b_idx in range(num_blocks):
            val = 0
            for bit in bits_slice[b_idx*5 : (b_idx+1)*5]:
                val = (val << 1) | bit
            
            # Letra 24
            if val < 24:
                letras_24.append(bacon_alphabet_24[val])
            else:
                letras_24.append('?')
                
            # Letra 26
            if val < 26:
                letras_26.append(bacon_alphabet_26[val])
            else:
                letras_26.append('?')
                
        txt_24 = ''.join(letras_24)
        txt_26 = ''.join(letras_26)
        
        # Guardar como candidatos
        candidatos.add(txt_24)
        candidatos.add(txt_26)
        candidatos.add(hashlib.sha256(txt_24.encode('ascii')).hexdigest())
        candidatos.add(hashlib.sha256(txt_26.encode('ascii')).hexdigest())
        
        # 2. Agrupar de 8 en 8 bits (1 byte)
        num_bytes = len(bits_slice) // 8
        b_list = []
        for b_idx in range(num_bytes):
            val = 0
            for bit in bits_slice[b_idx*8 : (b_idx+1)*8]:
                val = (val << 1) | bit
            b_list.append(val)
        raw_bytes = bytes(b_list)
        candidatos.add(raw_bytes)
        candidatos.add(raw_bytes.hex())
        candidatos.add(hashlib.sha256(raw_bytes).hexdigest())
        if len(raw_bytes) >= 32:
            candidatos.add(raw_bytes[:32])

# Mascara XOR de abba1 (104 bits) sobre faed en bits
abba1_bits = [1 if c == 'b' else 0 for c in abba1] # 104 bits
for part_name, part_fn in particiones:
    bits_faed = [part_fn(c) for c in faed] # 570 bits
    # XOR repetido
    xor_bits = [bits_faed[i] ^ abba1_bits[i % len(abba1_bits)] for i in range(len(bits_faed))]
    # De 8 en 8
    b_xor = []
    for i in range(len(xor_bits) // 8):
        val = 0
        for b in xor_bits[i*8:(i+1)*8]: val = (val << 1) | b
        b_xor.append(val)
    raw_xor = bytes(b_xor)
    candidatos.add(raw_xor)
    candidatos.add(raw_xor.hex())
    candidatos.add(hashlib.sha256(raw_xor).hexdigest())
    if len(raw_xor) >= 32:
        candidatos.add(raw_xor[:32])

print(f"Total candidatos evaluados en Bacon multi-offset y XOR: {len(candidatos)}")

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

