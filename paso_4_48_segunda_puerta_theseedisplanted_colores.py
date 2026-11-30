# -*- coding: utf-8 -*-
"""
Paso 4.48: Criptoanálisis de la "Segunda Puerta" ("There is Another DOOR"):
Desensamblado Cromático de theseedisplanted.html (Black, Blue, Red), la Pista de Navidad de Primos + "Zeroed Out",
las Directivas de Terminal y la Apertura de Gate 1 y Gate 2
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [DIANA PRINCIPAL: GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert de los 8 nombres de archivo de imagen de theseedisplanted.html y su partición cromática
  - Control 4: Assert de la frase de Phase 1 ("theflowerblossomsthroughwhatseemstobeaconcretesurface") y su SHA-256
  - Control 5: Verificación byte a byte de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d)
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Assert de los 8 nombres de archivo de imagen de theseedisplanted.html
raw_html = open(BASE_DIR / "theseedisplanted.html", "r", encoding="utf-8").read()
img_names_expected = [
    "black_banking - war.png",
    "blue_ca.png",
    "blue_dig_i.png",
    "blue_lock_lo.png",
    "red_crypto_gic.png",
    "red_n_you.png",
    "red_open_lock_n_ing.png",
    "red_t.png"
]
for im in img_names_expected:
    assert im in raw_html
assert "Good luck little bunny hunter ;)" in raw_html
assert "/phase1verification" in raw_html
print(f"  [CONTROL 3] 8 imágenes de theseedisplanted.html y 'bunny hunter' verificados al 100%")

# Control 4: Assert de Phase 1
p1_pw = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
h_p1 = hashlib.sha256(p1_pw.encode('ascii')).hexdigest()
assert h_p1.startswith("5ac40783")
assert h_p1 == "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
print(f"  [CONTROL 4] Solución de Phase 1 ('theflowerblossoms...') verificada")

# Control 5: Verificación byte a byte de ct_salphaseion.txt
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: SEGUNDA PUERTA Y REENSAMBLADO CROMÁTICO
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CLAVES: SEGUNDA PUERTA Y DESENSAMBLADO CROMÁTICO")
print("=" * 80)

candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

# --- A. Familia "There is Another DOOR" y "Bunny Hunter" ---
another_door_tokens = [
    "thereisanotherdoor",
    "there is another door",
    "There is Another DOOR",
    "There is Another Door",
    "There is another door",
    "There is another DOOR",
    "another door",
    "anotherdoor",
    "Another Door",
    "Another DOOR",
    "ANOTHER DOOR",
    "the other door",
    "theotherdoor",
    "second door",
    "seconddoor",
    "seconddooropen",
    "door2",
    "door_2",
    # Bunny hunter
    "littlebunnyhunter",
    "little bunny hunter",
    "good luck little bunny hunter",
    "goodlucklittlebunnyhunter",
    "bunny hunter",
    "bunnyhunter",
    "rabbit hunter",
    "rabbithunter",
    "rabbits nest",
    "rabbitsnest"
]
for adt in another_door_tokens:
    add_cand(adt)
    add_cand(adt.lower())
    add_cand(adt.upper())

# --- B. Familia Fragmentos Cromáticos de theseedisplanted.html ---
# Negro
black_frags = ["banking", "war", "bankingwar", "banking war", "banking - war"]
# Azul
blue_frags_raw = ["ca", "dig_i", "lock_lo"]
blue_frags_clean = ["ca", "digi", "lock", "lo", "logic", "calogic", "logicca", "cadigi", "digica"]
# Rojo
red_frags_raw = ["crypto_gic", "n_you", "open_lock_n_ing", "t"]
red_frags_clean = ["crypto", "gic", "you", "open", "lock", "ning", "t", "warning", "cryptologic", "openlock"]

# Todas las permutaciones de fragmentos azules (3! = 6)
for p in itertools.permutations(["ca", "dig_i", "lock_lo"]):
    add_cand("".join(p))
    add_cand("_".join(p))
    add_cand(" ".join(p))

for p in itertools.permutations(["ca", "lo", "gic"]):
    add_cand("".join(p))
    add_cand("".join(p).lower())

# Todas las permutaciones de fragmentos rojos (4! = 24)
for p in itertools.permutations(["crypto_gic", "n_you", "open_lock_n_ing", "t"]):
    add_cand("".join(p))
    add_cand("_".join(p))

for p in itertools.permutations(["warning", "crypto", "logic", "you"]):
    add_cand("".join(p))
    add_cand(" ".join(p))
    add_cand("_".join(p))

# Fusión Azul + Rojo + Negro
recombinaciones_cancion = [
    "the warning logic",
    "thewarninglogic",
    "logic the warning",
    "logicthewarning",
    "warning logic",
    "warninglogic",
    "crypto logic",
    "cryptologic",
    "banking war",
    "bankingwar",
    "banking war warning logic",
    "bankingwarwarninglogic",
    "war ning lo gic",
    "warninglogicbanking",
    "the warning by logic",
    "thewarningbylogic",
    "the warning inner mix",
    "thewarninginnermix"
]
for rc in recombinaciones_cancion:
    add_cand(rc)
    add_cand(rc.lower())
    add_cand(rc.upper())

# --- C. Pista Oficial de Navidad (Primos {2,3,5,7} y Zeroed Out) ---
# Filtrado de celdas y primos sobre los tokens cromáticos
primos_puros = ["2", "3", "5", "7", "2357", "7532", "2,3,5,7", "2 3 5 7", "2_3_5_7"]
for pr in primos_puros:
    add_cand(pr)
    add_cand(f"prime{pr}")
    add_cand(f"primes{pr}")
    add_cand(f"yellowblueprimes{pr}")
    add_cand(f"ybp{pr}")

# Vaciado (Zeroed Out) de posiciones
zero_out_tokens = [
    "zeroedout",
    "zeroed out",
    "some characters need to be zeroed out",
    "somecharactersneedtobezeroedout",
    "if you know how the array is indexed",
    "ifyouknowhowthearrayisindexed",
    "prime numbers required to proceed",
    "primenumbersrequiredtoproceed",
    "the prime part 2,3,5,7",
    "theprimepart2357",
    "zeroed",
    "zero_out"
]
for zt in zero_out_tokens:
    add_cand(zt)
    add_cand(zt.lower())

# --- D. Acoplamiento Cruzado con Directivas de Terminal y Salvación ---
directivas_term = [
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "anstoo",
    "thispassword",
    "enter",
    "salvation",
    "salphaseion",
    "ciaobellao",
    "causality",
    "479484",
    "6108766549978798108108736759668",
    p1_pw
]

nucleares_segunda_puerta = [
    "thereisanotherdoor",
    "anotherdoor",
    "littlebunnyhunter",
    "rabbitsnest",
    "thewarninglogic",
    "warninglogic",
    "cryptologic",
    "bankingwar",
    "salvation",
    "salphaseion",
    "2357",
    "zeroedout"
]

for n in nucleares_segunda_puerta:
    for d in ["enter", "thispassword", "ourfirsthintisyourlastcommand", "anstoo", ""]:
        if d:
            add_cand(f"{n}{d}")
            add_cand(f"{d}{n}")
            add_cand(f"{n}_{d}")
        else:
            add_cand(n)

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA EN OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evaluaciones_openssl = 0

lista_candidatos = sorted(list(candidatos_base))
n_cands = len(lista_candidatos)

for i, cand in enumerate(lista_candidatos):
    c_bytes = cand.encode("utf-8", errors="ignore")
    
    # Derivaciones bajo la Ley Universal shabef
    h_sha_lower = hashlib.sha256(c_bytes).hexdigest().encode("ascii")
    h_sha_upper = hashlib.sha256(c_bytes).hexdigest().upper().encode("ascii")
    h_sha_raw = hashlib.sha256(c_bytes).digest()
    h_sha_double = hashlib.sha256(hashlib.sha256(c_bytes).digest()).hexdigest().encode("ascii")
    
    variantes_pass = [
        c_bytes,
        h_sha_lower,
        h_sha_upper,
        h_sha_raw,
        h_sha_double
    ]
    
    # Evaluar SECP en los digests de 32 bytes
    evaluar_secp(h_sha_raw, f"sha256_raw:{cand[:16]}")
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar prioritariamente en ct_salphaseion (96B) [GATE 2]
            res_salph = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res_salph and res_salph["valid_pad"] and res_salph["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res_salph["racha"], res_salph["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_salph['racha']}")
                print(f"    Plaintext (64B): {res_salph['pt_unpadded']}")
            
            # Evaluar SECP en plaintext descifrado de salphaseion
            if res_salph and res_salph["pt_padded"]:
                evaluar_secp(res_salph["pt_padded"][:32], f"pt_salph_off0:{cand[:12]}")
                if len(res_salph["pt_padded"]) >= 64:
                    evaluar_secp(res_salph["pt_padded"][32:64], f"pt_salph_off32:{cand[:12]}")
            
            # 2. Probar en ct_p32_trailing (96B) [GATE 1]
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext (64B): {res_trail['pt_unpadded']}")
            
            # 3. Probar en ct_cosmic (1344B) [GATE 4]
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_unpadded'][:80]}")

    if (i + 1) % 500 == 0 or (i + 1) == n_cands:
        elapsed = time.time() - t0
        rate = total_evaluaciones_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {i+1}/{n_cands} ({((i+1)/n_cands)*100:.1f}%) | OpenSSL ops: {total_evaluaciones_openssl} | Vel: {rate:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

t_total = time.time() - t0

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.48",
    "descripcion": "Criptoanálisis de la Segunda Puerta (There is Another DOOR) y Desensamblado Cromático",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_48_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_48_results.json'}")
