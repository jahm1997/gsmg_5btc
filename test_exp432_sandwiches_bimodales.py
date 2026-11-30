# Experimento 432: Hipotesis 4 - Sandwiches Bimodales de SalPhaseIon con enter y shabef
import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EXP 432: SANDWICHES BIMODALES SHABEF [A] ENTER [B] ANSTOO")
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
                if len(pt_clean) in (64, 51, 52):
                    try:
                        s_txt = pt_clean.decode('ascii')
                        if all(c in '0123456789abcdefABCDEF' for c in s_txt) or s_txt.startswith(('5', 'K', 'L')):
                            return ("CRITERIO_C_HEX_WIF", hname, pt_clean)
                    except:
                        pass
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

# Control positivo plantado
ctrl_salt = b'87654321'
ctrl_key_iv = b''
d_i = b''
ctrl_pw = b'CONTROL_POSITIVO_EXP432'
while len(ctrl_key_iv) < 48:
    h = hashlib.sha256()
    h.update(d_i + ctrl_pw + ctrl_salt)
    d_i = h.digest()
    ctrl_key_iv += d_i
cipher_ctrl = AES.new(ctrl_key_iv[:32], AES.MODE_CBC, ctrl_key_iv[32:48])
ctrl_pt = b'TEST_CONTROL_432_PLAINTEXT_OK_1234567890123456789012345678'
pad_len = 16 - (len(ctrl_pt) % 16)
ctrl_ct = b'Salted__' + ctrl_salt + cipher_ctrl.encrypt(ctrl_pt + bytes([pad_len]) * pad_len)
assert test_password(ctrl_pw.decode('ascii'), ctrl_ct, 'ctrl') is not None
print("[OK] Control positivo verificado al 100%")

# Generacion de combinaciones bimodales
first_hints = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "followthewhiterabbit",
    "ourfirsthintisyourlastcommand",
    "thispassword",
    "warning"
]

last_commands = [
    "hashthetext",
    "enter",
    "\n",
    "\r\n",
    "openssl",
    "quit"
]

answers_2 = [
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "ciaobellao",
    "89727c59e7cbba68c341ce43bf7e79c4a8cf3fe84d1c1cf9231f4ffb4b0e6a32",
    "theprivatekeysbelongtohalfandbetterhalf"
]

separadores = ["", "\n", "\r\n", " ", ":", "-"]

candidatos = set()

# Estructura 1: sha256(A) + sep + sha256(B)
for fh in first_hints:
    h_a_hex = hashlib.sha256(fh.encode('utf-8')).hexdigest()
    h_a_raw = hashlib.sha256(fh.encode('utf-8')).digest()
    for ans in answers_2:
        h_b_hex = hashlib.sha256(ans.encode('utf-8')).hexdigest()
        h_b_raw = hashlib.sha256(ans.encode('utf-8')).digest()
        
        # Concatenacion hex con separadores
        for sep in separadores:
            candidatos.add(f"{h_a_hex}{sep}{h_b_hex}")
            candidatos.add(f"{h_b_hex}{sep}{h_a_hex}")
        
        # Bytes crudos (32 + 32 = 64 bytes)
        candidatos.add(h_a_raw + h_b_raw)
        candidatos.add(h_b_raw + h_a_raw)
        
        # XOR de digests (32 bytes)
        xor_raw = bytes([x ^ y for x, y in zip(h_a_raw, h_b_raw)])
        candidatos.add(xor_raw)
        candidatos.add(xor_raw.hex())
        candidatos.add(hashlib.sha256(xor_raw).hexdigest())

# Estructura 2: sha256(first_hint + enter + ans)
for fh in first_hints:
    for cmd in ["enter", "\n", ""]:
        for ans in answers_2:
            s_full = f"{fh}{cmd}{ans}"
            candidatos.add(s_full)
            candidatos.add(hashlib.sha256(s_full.encode('utf-8')).hexdigest())
            candidatos.add(hashlib.sha256(s_full.encode('utf-8')).digest())

print(f"Total candidatos generados: {len(candidatos)}")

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

