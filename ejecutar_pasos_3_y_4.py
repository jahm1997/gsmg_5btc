import os
import hashlib
from Crypto.Cipher import AES

# Cargar archivos de candados
candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), ('ct_p32_trailing.txt', 'p32_trailing'), ('ct_cosmic.txt', 'ct_cosmic')]:
    if os.path.exists(fname):
        with open(fname, 'rb') as f:
            candados[cname] = f.read()

print("Candados cargados:", {k: len(v) for k, v in candados.items()})

def decrypt_openssl(ct_raw, passphrase):
    if len(ct_raw) < 16 or ct_raw[:8] != b'Salted__':
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    pwd_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    
    # 2019: OpenSSL 1.1.0 usa sha256 por defecto, 1.0.2 usaba md5
    for hash_name in ['sha256', 'md5', 'sha512', 'sha1']:
        d = b''
        d_i = b''
        while len(d) < 48: # 32 key + 16 iv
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
                # Verificar legibilidad
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:
                    return (hash_name, pt_clean)
        except Exception:
            pass
    return None

# =========================================================================
# PASO 3: ABRIR CANDADOS INTERMEDIOS (salph_inner y p32_trailing)
# =========================================================================
print("\n" + "="*60)
print("EJECUTANDO PASO 3: APERTURA DE CANDADOS DE 80 BYTES")
print("="*60)

# Ingredientes y palabras del autor
ingredientes = [
    "youwon",
    "desk",
    "youwondesk",
    "you won desk",
    "thispassword",
    "enter",
    "ourfirsthintisyourlastcommand",
    "shabefanstoo",
    "withoutfurtherado",
    "salvation",
    "salphaseion",
    "thematrixhasyou",
    "ciaobellao",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yellowblueprimes",
    "479484",
    "6108766549978798108108736759668",
    "aproblem",
    "problem",
    "choice",
    "yinyang",
    "yin yang",
    "yingyang",
    "ying yang"
]

# Pruebas directas y combinaciones
combinaciones = []
for w1 in ["thispassword", "enter", "ourfirsthintisyourlastcommand", "youwon", "desk", "shabefanstoo"]:
    for w2 in ["thispassword", "enter", "ourfirsthintisyourlastcommand", "youwon", "desk", "ciaobellao"]:
        combinaciones.append(w1 + w2)
        combinaciones.append(w1 + " " + w2)
        combinaciones.append(w1 + "\n" + w2)

candidatos_totales = set(ingredientes + combinaciones)
print(f"Total contraseñas a probar en Paso 3: {len(candidatos_totales)}")

hits_p3 = []
for cname in ['salph_inner', 'p32_trailing']:
    if cname in candados:
        ct = candados[cname]
        for pwd in candidatos_totales:
            res = decrypt_openssl(ct, pwd)
            if res:
                hname, pt = res
                hits_p3.append((cname, pwd, hname, pt))
                print(f"[!] CANDADO ABIERTO: {cname} | Pass: '{pwd}' | Hash: {hname}")
                print(f"    Texto plano: {pt}")

if not hits_p3:
    print("Paso 3: Ninguna combinación trivial abrió directamente los candados de 80 bytes.")

# =========================================================================
# PASO 4: DESENCRIPTAR ct_cosmic.txt (1,328 BYTES) Y EXTRAER LLAVES
# =========================================================================
print("\n" + "="*60)
print("EJECUTANDO PASO 4: ATAQUE A ct_cosmic.txt (RECETA MAESTRA)")
print("="*60)

# Passphrase = yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice + yinyang
ybp_candidates = [
    "479484", # Suma de primos amarillos y azules
    "yellowblueprimes",
    "479",
    "484"
]

msl_candidates = [
    "6108766549978798108108736759668", # 31 digitos suma filas y columnas
    "matrixsumlist"
]

lw_candidates = [
    "ciaobellao",
    "aproblem",
    "problem",
    "lastwordsbeforearchichoice",
    "choice"
]

yy_candidates = [
    "yinyang",
    "yin yang",
    "yingyang",
    "ying yang",
    "salvation",
    "youwon",
    "desk",
    "thispassword"
]

seps = ["", " ", "_", "-", "+", ":"]

print("Probando ensamblaje de la Receta Maestra contra ct_cosmic.txt...")
ct_cosmic = candados.get('ct_cosmic', None)

hit_cosmic = None
if ct_cosmic:
    count = 0
    for ybp in ybp_candidates:
        for msl in msl_candidates:
            for lw in lw_candidates:
                for yy in yy_candidates:
                    for s in seps:
                        passphrase = f"{ybp}{s}{msl}{s}{lw}{s}{yy}"
                        count += 1
                        res = decrypt_openssl(ct_cosmic, passphrase)
                        if res:
                            hit_cosmic = (passphrase, res)
                            print(f"\n[!!!] EXITO HISTORICO - ct_cosmic DESCIFRADO [!!!]")
                            print(f"Passphrase: {passphrase}")
                            print(f"Texto plano ({len(res[1])} bytes):")
                            print(res[1][:300])
                            break
                    if hit_cosmic: break
                if hit_cosmic: break
            if hit_cosmic: break
        if hit_cosmic: break
    print(f"Evaluadas {count} variantes de la Receta Maestra de 4 ingredientes.")

if not hit_cosmic:
    print("Paso 4: La combinación directa con los candidatos actuales no abrió ct_cosmic.txt.")
    print("Esto confirma que yinyang (o el formato exacto de unión) requiere el valor exacto cerrado de faed/candados intermedios.")

