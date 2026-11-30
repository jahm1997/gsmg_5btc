import os
import base64
import hashlib
from Crypto.Cipher import AES

# Cargar archivos decodificando Base64
candados_raw = {}
archivos = [
    ('ct_salphaseion.txt', 'salph_inner'),
    ('ct_p32_trailing.txt', 'p32_trailing'),
    ('ct_cosmic.txt', 'ct_cosmic')
]

for fname, cname in archivos:
    if os.path.exists(fname):
        with open(fname, 'rb') as f:
            data = f.read().strip()
            try:
                raw = base64.b64decode(data)
                candados_raw[cname] = raw
                print(f"Candado {cname}: cargado y decodificado de base64. Len={len(raw)} bytes, header={raw[:8]}")
            except Exception as e:
                print(f"Error base64 en {fname}: {e}")

def decrypt_openssl(ct_raw, passphrase):
    if len(ct_raw) < 16 or ct_raw[:8] != b'Salted__':
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    pwd_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    
    # Probar sha256 y md5
    for hash_name in ['sha256', 'md5']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hash_name)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        key = d[:32]
        iv = d[32:48]
        
        try:
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ciphertext)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and (printable / len(pt_clean)) >= 0.85:
                    return (hash_name, pt_clean.decode('utf-8', errors='ignore'))
        except Exception:
            pass
    return None

# =========================================================================
# PASO 3 REAL: PROBAR CANDADOS INTERMEDIOS (BASE64 DECODED)
# =========================================================================
print("\n" + "="*60)
print("EJECUTANDO PASO 3 CON BYTES REALES (DECODIFICADOS DE BASE64)")
print("="*60)

candidatos_p3 = [
    "thispassword",
    "enter",
    "ourfirsthintisyourlastcommand",
    "youwon",
    "desk",
    "youwondesk",
    "you won desk",
    "shabefanstoo",
    "withoutfurtherado",
    "salvation",
    "thematrixhasyou",
    "ciaobellao"
]

hits_p3 = []
for cname in ['salph_inner', 'p32_trailing']:
    if cname in candados_raw:
        ct = candados_raw[cname]
        for pwd in candidatos_p3:
            res = decrypt_openssl(ct, pwd)
            if res:
                hits_p3.append((cname, pwd, res))
                print(f"[!] CANDADO ABIERTO: {cname} | Pass: '{pwd}' | Hash: {res[0]}")
                print(f"    Texto plano:\n{res[1]}")

if not hits_p3:
    print("Paso 3: Ninguna clave simple abrió los candados intermedios.")

# =========================================================================
# PASO 4 REAL: PROBAR ct_cosmic (BASE64 DECODED)
# =========================================================================
print("\n" + "="*60)
print("EJECUTANDO PASO 4 CON BYTES REALES DE ct_cosmic (1344 BYTES)")
print("="*60)

ct_cosmic_raw = candados_raw.get('ct_cosmic')
if ct_cosmic_raw:
    ybp_list = ["479484", "yellowblueprimes"]
    msl_list = ["6108766549978798108108736759668", "matrixsumlist"]
    lw_list = ["ciaobellao", "aproblem", "problem", "lastwordsbeforearchichoice"]
    yy_list = ["yinyang", "yin yang", "salvation", "youwon", "desk", "thispassword"]
    
    count = 0
    hit_cosmic = None
    for ybp in ybp_list:
        for msl in msl_list:
            for lw in lw_list:
                for yy in yy_list:
                    for sep in ["", " ", "_", "-", "+"]:
                        pwd = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                        count += 1
                        res = decrypt_openssl(ct_cosmic_raw, pwd)
                        if res:
                            hit_cosmic = (pwd, res)
                            print(f"\n[!!!] EXITO HISTORICO - ct_cosmic DESCIFRADO [!!!]")
                            print(f"Passphrase: {pwd}")
                            print(f"Texto plano ({len(res[1])} bytes):")
                            print(res[1][:300])
                            break
                    if hit_cosmic: break
                if hit_cosmic: break
            if hit_cosmic: break
        if hit_cosmic: break
    print(f"Evaluadas {count} combinaciones maestras sobre ct_cosmic decodificado.")
    if not hit_cosmic:
        print("Paso 4: ct_cosmic permanece cerrado. Confirma que 'yinyang' o la directiva exacta depende de la llave que entregan los candados intermedios.")

