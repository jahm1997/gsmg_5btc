# Experimento 431: Hipotesis 5 - shabef como SHA-256 + Beaufort y KDFs con digests alternativos
import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EXP 431: SHABEF COMO SHA-256 + BEAUFORT / DIGESTS ALTERNATIVOS")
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
        print(f"Cargado {cname}: {len(candados[cname])} bytes")

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Beaufort clasico alfabetico A..Z
def beaufort_alpha(text, key):
    t = text.upper()
    k = key.upper()
    res = []
    ki = 0
    for c in t:
        if 'A' <= c <= 'Z':
            kc = k[ki % len(k)]
            p_val = ord(c) - ord('A')
            k_val = ord(kc) - ord('A')
            c_val = (k_val - p_val) % 26
            res.append(chr(ord('A') + c_val))
            ki += 1
        else:
            res.append(c)
    return ''.join(res)

def vigenere_alpha(text, key):
    t = text.upper()
    k = key.upper()
    res = []
    ki = 0
    for c in t:
        if 'A' <= c <= 'Z':
            kc = k[ki % len(k)]
            p_val = ord(c) - ord('A')
            k_val = ord(kc) - ord('A')
            c_val = (p_val + k_val) % 26
            res.append(chr(ord('A') + c_val))
            ki += 1
        else:
            res.append(c)
    return ''.join(res)

# Oraculo multicapa
def test_password(pwd_input, candado_bytes, cname):
    salt = candado_bytes[8:16]
    ciphertext = candado_bytes[16:]
    
    pwd_bytes = pwd_input.encode('utf-8') if isinstance(pwd_input, str) else pwd_input
    
    # Probar todos los digests en OpenSSL EVP_BytesToKey
    digests = ['sha256', 'md5', 'sha1', 'sha512', 'ripemd160']
    
    for hname in digests:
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
                
                # Criterio A: Dos claves SECP256K1
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("CRITERIO_A_SECP256K1", hname, pt_clean)
                
                # Criterio B: Texto legible
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                    return ("CRITERIO_B_ASCII", hname, pt_clean)
                
                # Criterio C: Hex / WIF
                if len(pt_clean) in (64, 51, 52):
                    try:
                        s_txt = pt_clean.decode('ascii')
                        if all(c in '0123456789abcdefABCDEF' for c in s_txt) or s_txt.startswith(('5', 'K', 'L')):
                            return ("CRITERIO_C_HEX_WIF", hname, pt_clean)
                    except:
                        pass
        except Exception:
            pass
            
    # Si pwd_bytes tiene 32 bytes exactos, probar RAW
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

# Control positivo plantado
ctrl_salt = b'12345678'
ctrl_key_iv = b''
d_i = b''
ctrl_pw = b'CONTROL_POSITIVO_SHABEF_431'
while len(ctrl_key_iv) < 48:
    h = hashlib.sha256()
    h.update(d_i + ctrl_pw + ctrl_salt)
    d_i = h.digest()
    ctrl_key_iv += d_i
cipher_ctrl = AES.new(ctrl_key_iv[:32], AES.MODE_CBC, ctrl_key_iv[32:48])
ctrl_pt = b'CONTROL_VERIFICADO_SUCCESS_SECRET_MESSAGE_PLAINTEXT_1234'
pad_len = 16 - (len(ctrl_pt) % 16)
ctrl_pt_padded = ctrl_pt + bytes([pad_len]) * pad_len
ctrl_ct = b'Salted__' + ctrl_salt + cipher_ctrl.encrypt(ctrl_pt_padded)

# Test de control
ctrl_res = test_password(ctrl_pw.decode('ascii'), ctrl_ct, 'control')
if ctrl_res:
    print(f"[OK] Control positivo verificado al 100%: {ctrl_res[0]} con KDF {ctrl_res[1]}")
else:
    print("[ERROR] Fallo en el control positivo plantado!")
    sys.exit(1)

# Construccion exhaustiva de candidatos
# Concepto 1: shabef = SHA-256 + Beaufort
# Textos clave de SalPhaseIon:
# ourfirsthintisyourlastcommand
# thispassword
# ciaobellao
# enter
# thematrixhasyou (clave beaufort historica en Fase 3.2)
# lastwordsbeforearchichoice
# matrixsumlist
# yellowblueprimes

textos_base = [
    "ourfirsthintisyourlastcommand",
    "thispassword",
    "ciaobellao",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "followthewhiterabbit",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "hashthetext",
    "89727c59e7cbba68c341ce43bf7e79c4a8cf3fe84d1c1cf9231f4ffb4b0e6a32",
    "yellowblueprimes",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yinyang",
    "enter"
]

claves_beaufort = [
    "THEMATRIXHASYOU",
    "THISPASSWORD",
    "OURFIRSTHINTISYOURLASTCOMMAND",
    "CIAOBELLAO",
    "CAUSALITY",
    "ENTER"
]

candidatos_generados = set()

# 1. Beaufort directo y luego SHA-256 (shabef = SHA(Beaufort(texto)))
for t in textos_base:
    for k in claves_beaufort:
        b_res = beaufort_alpha(t, k).lower()
        v_res = vigenere_alpha(t, k).lower()
        
        # Como texto directo
        candidatos_generados.add(b_res)
        candidatos_generados.add(v_res)
        
        # sha256 hex y digest
        candidatos_generados.add(hashlib.sha256(b_res.encode('utf-8')).hexdigest())
        candidatos_generados.add(hashlib.sha256(b_res.encode('utf-8')).digest())
        candidatos_generados.add(hashlib.sha256(v_res.encode('utf-8')).hexdigest())
        candidatos_generados.add(hashlib.sha256(v_res.encode('utf-8')).digest())

# 2. Beaufort aplicado al hash SHA-256 (shabef = Beaufort(SHA(texto)))
for t in textos_base:
    h_hex = hashlib.sha256(t.encode('utf-8')).hexdigest()
    for k in claves_beaufort:
        b_hex = beaufort_alpha(h_hex, k).lower()
        candidatos_generados.add(b_hex)

# 3. Receta cosmica combinada con shabef
# yellowblueprimes (479484) + matrixsumlist (610876...) + ciaobellao
ybp = "479484"
msl = "6108766549978798108108736759668"
ciao = "ciaobellao"

recetas_base = [
    f"{ybp}{msl}{ciao}",
    f"{ybp} {msl} {ciao}",
    f"{ybp}_{msl}_{ciao}",
    f"{ybp}-{msl}-{ciao}",
    f"{msl}{ciao}",
    f"{ybp}{msl}"
]

for r in recetas_base:
    candidatos_generados.add(r)
    candidatos_generados.add(hashlib.sha256(r.encode('utf-8')).hexdigest())
    candidatos_generados.add(hashlib.sha256(r.encode('utf-8')).digest())
    for k in claves_beaufort:
        b_r = beaufort_alpha(r, k).lower()
        candidatos_generados.add(b_r)
        candidatos_generados.add(hashlib.sha256(b_r.encode('utf-8')).hexdigest())

print(f"Total candidatos a evaluar: {len(candidatos_generados)}")

hits = 0
evals = 0
paddings_ok = 0

for cand in candidatos_generados:
    for cname, cdata in candados.items():
        evals += 1
        res = test_password(cand, cdata, cname)
        if res:
            crit, kdf, pt = res
            print(f"\n[!!!] HIT EN {cname}! Criterio: {crit} | KDF: {kdf}")
            print(f"Candidato: {cand}")
            print(f"PT hex: {pt.hex()}")
            hits += 1

print(f"\nResumen de evaluacion:")
print(f"Operaciones de descifrado evaluadas: {evals}")
print(f"Candados abiertos: {hits}")

