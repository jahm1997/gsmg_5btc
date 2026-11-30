import os
import sys
import json
import base64
import hashlib
from collections import Counter
from Crypto.Cipher import AES

print("=" * 80)
print("AUDITORIA CRIPTOGRAFICA Y LINGUISTICA DE LOS 6 SEGMENTOS DE S0 (DELIMITADOS POR X)")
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

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Cargar BIP39
wordlist_path = os.path.join(base_dir, 'wordlist_bip39.txt')
bip39_words = set()
if os.path.exists(wordlist_path):
    with open(wordlist_path, 'r') as f:
        bip39_words = set(line.strip().lower() for line in f if line.strip())

def test_key(pwd):
    pwd_bytes = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    for cname, candado_bytes in candados.items():
        salt = candado_bytes[8:16]
        ct = candado_bytes[16:]
        for hname in ['sha256', 'md5', 'sha1', 'sha512']:
            d = b''; d_i = b''
            while len(d) < 48:
                h = hashlib.new(hname)
                h.update(d_i + pwd_bytes + salt)
                d_i = h.digest(); d += d_i
            cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
            try:
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    pt_clean = pt[:-pad]
                    # Criterio A: 64 bytes exactos (2 claves SECP256k1)
                    if len(pt_clean) == 64:
                        k1 = int.from_bytes(pt_clean[:32], 'big')
                        k2 = int.from_bytes(pt_clean[32:], 'big')
                        if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                            return (cname, "DOS_CLAVES_CRUDAS", hname, pt_clean)
                    # Criterio B: Legible
                    printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13, 9))
                    if len(pt_clean) >= 8 and printable / len(pt_clean) >= 0.75:
                        return (cname, "TEXTO_LEGIBLE", hname, pt_clean)
            except Exception:
                pass
    return None

# Definicion de s0 y los 6 segmentos
s0 = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
partes = s0.split('x')
print(f"Total segmentos delimitados por 'x': {len(partes)}\n")

hits_globales = []

for idx, seg in enumerate(partes):
    print("=" * 70)
    print(f"SEGMENTO {idx + 1} (Longitud {len(seg)} caracteres): '{seg}'")
    print("=" * 70)
    
    # 1. Analisis de rotaciones Caesar (ROT-1 a ROT-25)
    rot_con_palabras = []
    for rot in range(1, 26):
        rot_txt = "".join(chr(ord('a') + (ord(c) - ord('a') + rot) % 26) for c in seg)
        # Buscar palabras de longitud >= 3 en la rotacion
        for w in bip39_words:
            if len(w) >= 4 and w in rot_txt:
                rot_con_palabras.append((rot, w, rot_txt))
                
    if rot_con_palabras:
        print(f"  [+] Palabras encontradas en rotaciones Caesar:")
        for r, w, txt in rot_con_palabras[:5]:
            print(f"      ROT-{r:02d}: palabra '{w}' en '{txt}'")
    else:
        print(f"  [-] No se detectaron palabras en inglés en rotaciones Caesar.")
        
    # 2. Atbash
    atbash_txt = "".join(chr(ord('a') + (25 - (ord(c) - ord('a')))) for c in seg)
    atbash_bip = [w for w in bip39_words if len(w) >= 4 and w in atbash_txt]
    if atbash_bip:
        print(f"  [+] Atbash detectó palabras: {atbash_bip} en '{atbash_txt}'")
    else:
        print(f"  [-] Atbash: '{atbash_txt}' (sin palabras inglesas detectadas)")

    # 3. Pruebas directas del segmento contra los 3 candados
    candidatos_seg = [
        seg,
        seg.upper(),
        hashlib.sha256(seg.encode()).hexdigest(),
        hashlib.sha256(seg.encode()).digest(),
        hashlib.sha256(seg.upper().encode()).hexdigest(),
        atbash_txt,
        atbash_txt.upper()
    ]
    
    seg_hit = False
    for cand in candidatos_seg:
        res = test_key(cand)
        if res:
            cname, crit, hname, pt = res
            print(f"  [!!!] ¡HIT EN {cname}! Criterio: {crit} | KDF: {hname}")
            print(f"        Candidato: {cand}")
            print(f"        Plaintext hex: {pt.hex()}")
            hits_globales.append((idx + 1, cname, crit, cand, pt))
            seg_hit = True
            break
            
    if not seg_hit:
        print(f"  [-] Cero aperturas en los candados para el Segmento {idx + 1}.")
    print()

# ==============================================================================
# PRUEBAS DE COMBINACION DE SEGMENTOS
# ==============================================================================
print("=" * 70)
print("AUDITORIA DE COMBINACIONES DE SEGMENTOS")
print("=" * 70)

# El segmento 1 termina en youwon.
# Los segmentos 2, 3, 4 estan entre youwon y desk.
# El segmento 5 contiene desk.
# El segmento 6 es el sufijo final.

bloque_central = "".join(partes[1:4]) # Segmentos 2, 3, 4 concatenados
print(f"Bloque central (Seg 2+3+4, len {len(bloque_central)}): {bloque_central}")

candidatos_comb = [
    bloque_central,
    bloque_central.upper(),
    hashlib.sha256(bloque_central.encode()).hexdigest(),
    hashlib.sha256(bloque_central.encode()).digest(),
    f"youwon {bloque_central} desk",
    f"youwon_{bloque_central}_desk",
    partes[0] + partes[4], # youwon + desk
    partes[4] + partes[5], # desk + sufijo
]

comb_hits = 0
for cand in candidatos_comb:
    res = test_key(cand)
    if res:
        cname, crit, hname, pt = res
        print(f"  [!!!] ¡HIT EN COMBINACION! Candado: {cname} | Criterio: {crit}")
        print(f"        Candidato: {cand}")
        comb_hits += 1
        break

if comb_hits == 0:
    print("[-] Las combinaciones directas de los segmentos no abrieron los candados.")

print("\n" + "=" * 80)
print(f"RESUMEN FINAL: {len(hits_globales)} HITS OBTENIDOS EN LOS 6 SEGMENTOS")
print("=" * 80)

