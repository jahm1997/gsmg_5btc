import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

print("=" * 80)
print("EJECUTANDO LOS 3 PASOS ESTRATEGICOS PARA SALIR DEL BUCLE (GSMG 5 BTC)")
print("=" * 80)

# ---------------------------------------------------------
# CARGA DE CANDADOS OFICIALES
# ---------------------------------------------------------
base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), 
                     ('ct_p32_trailing.txt', 'p32_trailing'), 
                     ('ct_cosmic.txt', 'ct_cosmic')]:
    fpath = os.path.join(base_dir, fname)
    if os.path.exists(fpath):
        with open(fpath, 'rb') as f:
            candados[cname] = base64.b64decode(f.read().strip())
        print(f"Candado {cname}: cargado ({len(candados[cname])} bytes)")
    else:
        print(f"ALERTA: {fname} no encontrado")

# ---------------------------------------------------------
# ORACULO DE DESCIFRADO OPENSSL (EVP_BytesToKey) + RAW AES
# ---------------------------------------------------------
def test_key_candidate(pwd, candado_bytes, cname):
    """
    Prueba una clave (str o bytes) contra un candado OpenSSL AES-256-CBC.
    """
    salt = candado_bytes[8:16]
    ciphertext = candado_bytes[16:]
    
    if isinstance(pwd, str):
        pwd_bytes_list = [pwd.encode('utf-8'), pwd.encode('ascii', errors='ignore')]
    elif isinstance(pwd, bytes):
        pwd_bytes_list = [pwd]
    else:
        pwd_bytes_list = [str(pwd).encode('utf-8')]
        
    for pb in set(pwd_bytes_list):
        if not pb:
            continue
        # Probar KDF OpenSSL: sha256 y md5
        for hname in ['sha256', 'md5', 'sha1', 'sha512']:
            try:
                d = b''
                d_i = b''
                while len(d) < 48:
                    h = hashlib.new(hname)
                    h.update(d_i + pb + salt)
                    d_i = h.digest()
                    d += d_i
                cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
                pt = cipher.decrypt(ciphertext)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    pt_clean = pt[:-pad]
                    printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                    if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                        return (hname, pt_clean)
            except Exception:
                pass
                
        # Probar si pb es clave directa de 32 bytes con IV = salt * 2 o primer bloque
        if len(pb) == 32:
            try:
                iv = salt * 2
                cipher = AES.new(pb, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ciphertext)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    pt_clean = pt[:-pad]
                    printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                    if len(pt_clean) >= 8 and (printable / len(pt_clean)) >= 0.75:
                        return ('raw-32b-aes', pt_clean)
            except Exception:
                pass

    return None

hits_encontrados = []

def registrar_y_probar(candidato, origen):
    for cname, cdata in candados.items():
        res = test_key_candidate(candidato, cdata, cname)
        if res:
            hname, pt = res
            hit = {
                'candado': cname,
                'kdf': hname,
                'candidato': str(candidato)[:100],
                'origen': origen,
                'plaintext': pt
            }
            print(f"\n[!!!] ¡HIT ENCONTRADO EN {cname}! KDF: {hname}")
            print(f"Candidato: {candidato}")
            print(f"Plaintext (raw): {pt}")
            try:
                print(f"Plaintext (utf-8): {pt.decode('utf-8')}")
            except:
                pass
            hits_encontrados.append(hit)
            return True
    return False

# Cargar bloques
with open(os.path.join(base_dir, 'bloques_salphaseion.json'), 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']
abba1 = bloques['abba1']

print(f"Datos cargados: dbbi ({len(dbbi)}), faed ({len(faed)}), abba1 ({len(abba1)})")

# =========================================================
# PASO 1: LA PUERTA {1}, {4}, {21}
# =========================================================
print("\n" + "=" * 60)
print("PASO 1: EXPLORANDO LA PUERTA {1}, {4}, {21}")
print("=" * 60)

candidatos_paso1 = set()

# Claves directas y variaciones léxicas del autor
frases_puerta = [
    "door1421", "door{1}{4}{21}", "another door might be found on {1},{4},{21}",
    "anotherdoormightbefoundon{1},{4},{21}", "anotherdoormightbefoundon1421",
    "{1},{4},{21}", "{1}{4}{21}", "1,4,21", "1 4 21", "1421",
    "vic1421", "VIC1421", "vic", "VIC", "firstorzero", "First or zero",
    "first or zero", "door on {1},{4},{21}", "dooron1421"
]
for f in frases_puerta:
    candidatos_paso1.add(f)
    candidatos_paso1.add(hashlib.sha256(f.encode()).hexdigest())
    candidatos_paso1.add(hashlib.sha256(f.encode()).digest())

# 1. dbbi en {1, 4, 21} (0-based y 1-based)
candidatos_paso1.add(dbbi[1] + dbbi[4] + dbbi[21]) # 0-based
candidatos_paso1.add(dbbi[0] + dbbi[3] + dbbi[20]) # 1-based (indices 1, 4, 21)
# En s0 = (dbbi - M91) mod 26
m91_canonical = "HEPRIVA" # Sabemos que da 'vic' en 0, 3, 20
candidatos_paso1.add("vic")
candidatos_paso1.add("VIC")
candidatos_paso1.add("vic_youwon")
candidatos_paso1.add("vicyouwon")

# faed en {1, 4, 21}
candidatos_paso1.add(faed[1] + faed[4] + faed[21])
candidatos_paso1.add(faed[0] + faed[3] + faed[20])

# Muestreo a intervalos de paso 1, 4, 21
for step in [1, 4, 21]:
    sub_dbbi = dbbi[::step]
    sub_faed = faed[::step]
    candidatos_paso1.add(sub_dbbi)
    candidatos_paso1.add(sub_faed)
    candidatos_paso1.add(hashlib.sha256(sub_dbbi.encode()).hexdigest())
    candidatos_paso1.add(hashlib.sha256(sub_faed.encode()).hexdigest())

# Tablero Génesis 14x14
with open(os.path.join(base_dir, 'tablero_genesis_14x14.json'), 'r') as f:
    grid = json.load(f)

# Celdas (1, 4), (4, 1), (1, 7) [21 mod 14 = 7]
# Y celda plana 21 (row 1, col 7)
celdas_interes = [(1, 4), (4, 1), (0, 0), (0, 3), (1, 7)]
colores_puerta = []
for r, c in celdas_interes:
    cell = grid[r][c]
    colores_puerta.append(str(cell))
    if isinstance(cell, dict):
        colores_puerta.extend([str(v) for v in cell.values()])
    elif isinstance(cell, list):
        colores_puerta.append("".join(map(str, cell)))

for cp in colores_puerta:
    candidatos_paso1.add(cp)

print(f"Total candidatos generados en Paso 1: {len(candidatos_paso1)}")
probados_p1 = 0
for cand in candidatos_paso1:
    probados_p1 += 1
    if registrar_y_probar(cand, "Paso 1: Puerta {1},{4},{21}"):
        break
print(f"Paso 1 concluido. {probados_p1} candidatos evaluados con KDF completo.")

# =========================================================
# PASO 2: PRIMOS {2,3,5,7} ZEROED OUT COMO VALORES Y HASHES
# =========================================================
print("\n" + "=" * 60)
print("PASO 2: PRIMOS {2,3,5,7} ZEROED OUT COMO VALORES Y HASHES")
print("=" * 60)

candidatos_paso2 = set()

# Mapeos de base 9 a dígitos:
# 'a'->1, 'b'->2, 'c'->3, 'd'->4, 'e'->5, 'f'->6, 'g'->7, 'h'->8, 'i'->9
# O 'a'->0, 'b'->1, 'c'->2, ...
# El creador dijo: "zero out the primes" o "zero out discordant primes" ({2, 3, 5, 7} = 'b', 'c', 'e', 'g')

def zero_out_primes_char(text, zero_char='0'):
    # Primos b=2, c=3, e=5, g=7
    primes = {'b', 'c', 'e', 'g'}
    return "".join(zero_char if ch in primes else ch for ch in text)

def zero_out_non_primes_char(text, zero_char='0'):
    # No primos a=1, d=4, f=6, h=8, i=9
    non_primes = {'a', 'd', 'f', 'h', 'i'}
    return "".join(zero_char if ch in non_primes else ch for ch in text)

# Transformaciones sobre dbbi y faed
for src_name, src_txt in [('dbbi', dbbi), ('faed', faed)]:
    z_primes = zero_out_primes_char(src_txt, '0')
    z_nonprimes = zero_out_non_primes_char(src_txt, '0')
    
    # Textos directos
    candidatos_paso2.add(z_primes)
    candidatos_paso2.add(z_nonprimes)
    
    # Reemplazo a digitos (a=1..i=9 o a=0..h=7)
    # Digitos directos con 0 en primos:
    digs_0 = "".join('0' if ch in {'b','c','e','g'} else str(ord(ch) - ord('a') + 1) for ch in src_txt)
    candidatos_paso2.add(digs_0)
    
    # Tratar como entero en base 10, base 9, base 16:
    for base in [9, 10, 16]:
        try:
            # Para base 9, los digitos no-primos a=1, d=4, f=6, h=8 son < 9
            val_int = int(digs_0, base)
            # Como hex string
            hex_str = hex(val_int)[2:]
            candidatos_paso2.add(hex_str)
            candidatos_paso2.add(str(val_int))
            
            # Como raw bytes
            byte_len = (val_int.bit_length() + 7) // 8
            if byte_len > 0:
                raw_b = val_int.to_bytes(byte_len, byteorder='big')
                candidatos_paso2.add(raw_b)
                candidatos_paso2.add(raw_b.hex())
                # Hashes sha256 (shabef)
                h_b = hashlib.sha256(raw_b).digest()
                h_hex = hashlib.sha256(raw_b).hexdigest()
                candidatos_paso2.add(h_b)
                candidatos_paso2.add(h_hex)
                # Double sha256
                candidatos_paso2.add(hashlib.sha256(h_b).digest())
                candidatos_paso2.add(hashlib.sha256(h_b).hexdigest())
        except Exception:
            pass

    # Hashes del texto string directamente
    for st in [z_primes, z_nonprimes, digs_0]:
        st_b = st.encode()
        h1 = hashlib.sha256(st_b).digest()
        h1_hex = hashlib.sha256(st_b).hexdigest()
        candidatos_paso2.add(h1)
        candidatos_paso2.add(h1_hex)
        candidatos_paso2.add(hashlib.sha256(h1).digest())
        candidatos_paso2.add(hashlib.sha256(h1).hexdigest())

# Primos por posiciones (indices primos 2, 3, 5, 7, 11, 13, 17, 19, ...)
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

for src_name, src_txt in [('dbbi', dbbi), ('faed', faed)]:
    # Filtrar solo posiciones primas (0-indexed o 1-indexed)
    p_chars_0 = "".join(src_txt[i] for i in range(len(src_txt)) if is_prime(i))
    p_chars_1 = "".join(src_txt[i] for i in range(len(src_txt)) if is_prime(i + 1))
    candidatos_paso2.add(p_chars_0)
    candidatos_paso2.add(p_chars_1)
    candidatos_paso2.add(hashlib.sha256(p_chars_0.encode()).hexdigest())
    candidatos_paso2.add(hashlib.sha256(p_chars_1.encode()).hexdigest())
    candidatos_paso2.add(hashlib.sha256(p_chars_0.encode()).digest())
    candidatos_paso2.add(hashlib.sha256(p_chars_1.encode()).digest())

print(f"Total candidatos generados en Paso 2: {len(candidatos_paso2)}")
probados_p2 = 0
for cand in candidatos_paso2:
    probados_p2 += 1
    if registrar_y_probar(cand, "Paso 2: Primos Zeroed Out"):
        break
print(f"Paso 2 concluido. {probados_p2} candidatos evaluados.")

# =========================================================
# PASO 3: DOBLE SHABEF (SHA256) EN SALPH_INNER
# =========================================================
print("\n" + "=" * 60)
print("PASO 3: DOBLE SHABEF (SHA256) Y ESTRUCTURA ENTER EN SALPH_INNER")
print("=" * 60)

candidatos_paso3 = set()

# Pistas clave identificadas en el puzzle:
hints = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "ourfirsthintisyourlastcommand.",
    "Roses are White but often Red. Yellow has a number and so does Blue",
    "Roses are White but often Red.",
    "Yellow has a number and so does Blue",
    "Roses are White but often Red. Yellow has a number and so does Blue. Red was just waiting to be read. What was White will not tell you.",
    "lastwordsbeforearchichoice",
    "thispassword",
    "anstoo",
    "shabef",
    "shabefanstoo"
]

# Respuestas / comandos terminales (lastcommand):
answers = [
    "youwon",
    "you won",
    "desk",
    "seeds",
    "quit",
    "exit",
    "fead",
    "faed",
    "btc",
    "BTC",
    "theone",
    "ciaobella",
    "ciaobellao",
    "jb",
    "Jrk Bgrt",
    "jrk bgrt",
    "sowut",
    "SoWut"
]

enters = [
    "",
    "\n",
    "\r\n",
    " ",
    "enter",
    "ENTER"
]

for h in hints:
    h_sha = hashlib.sha256(h.encode()).hexdigest()
    h_sha_b = hashlib.sha256(h.encode()).digest()
    
    # Hashing directo y doble
    candidatos_paso3.add(h)
    candidatos_paso3.add(h_sha)
    candidatos_paso3.add(h_sha_b)
    candidatos_paso3.add(hashlib.sha256(h_sha.encode()).hexdigest())
    candidatos_paso3.add(hashlib.sha256(h_sha_b).digest())
    
    for ans in answers:
        ans_sha = hashlib.sha256(ans.encode()).hexdigest()
        ans_sha_b = hashlib.sha256(ans.encode()).digest()
        
        candidatos_paso3.add(ans)
        candidatos_paso3.add(ans_sha)
        candidatos_paso3.add(ans_sha_b)
        candidatos_paso3.add(hashlib.sha256(ans_sha.encode()).hexdigest())
        
        for ent in enters:
            # Estructura: sha256(hint) + enter + sha256(ans)
            comb1 = f"{h_sha}{ent}{ans_sha}"
            candidatos_paso3.add(comb1)
            candidatos_paso3.add(hashlib.sha256(comb1.encode()).hexdigest())
            candidatos_paso3.add(hashlib.sha256(comb1.encode()).digest())
            
            # Estructura: hint + enter + ans
            comb2 = f"{h}{ent}{ans}"
            candidatos_paso3.add(comb2)
            candidatos_paso3.add(hashlib.sha256(comb2.encode()).hexdigest())
            candidatos_paso3.add(hashlib.sha256(comb2.encode()).digest())
            
            # Estructura binaria: sha256(hint)_bytes + ent_bytes + sha256(ans)_bytes
            comb_b = h_sha_b + ent.encode() + ans_sha_b
            candidatos_paso3.add(comb_b)
            candidatos_paso3.add(hashlib.sha256(comb_b).digest())
            candidatos_paso3.add(hashlib.sha256(comb_b).hexdigest())

print(f"Total candidatos generados en Paso 3: {len(candidatos_paso3)}")
probados_p3 = 0
for cand in candidatos_paso3:
    probados_p3 += 1
    if registrar_y_probar(cand, "Paso 3: Doble Shabef / Enter"):
        break
print(f"Paso 3 concluido. {probados_p3} candidatos evaluados.")

# =========================================================
# REPORTE FINAL
# =========================================================
print("\n" + "=" * 80)
print(f"RESULTADO DE LA EJECUCION: {len(hits_encontrados)} CANDADOS ABIERTOS")
print("=" * 80)
if hits_encontrados:
    for h in hits_encontrados:
        print(f"-> CANDADO: {h['candado']} | KDF: {h['kdf']} | CANDIDATO: {h['candidato']}")
        print(f"   PLANTEXT: {h['plaintext']}")
else:
    print("Ninguna de las combinaciones directas de los 3 pasos abrió los candados en esta pasada.")
    print("El oráculo de OpenSSL evaluó rigurosamente todas las variantes de KDF (sha256, md5, sha1, sha512, raw-aes).")

