# -*- coding: utf-8 -*-
"""
Paso 4.45: Criptoanálisis de Gate 1 (ct_p32_trailing.txt):
Derivación de Claves a partir del Mensaje Canónico M91, la Dualidad HALF / BETTER HALF,
el Sad Board de Ajedrez y la Extracción Directa de las Claves Privadas de Bitcoin
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [DIANA PRINCIPAL]
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d)
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Decodificación canónica exacta de M91 a partir de VIC149 (91 chars)
  - Control 4: Verificación on-chain de direcciones de HALF y LUCY en SECP256K1
  - Control 5: Verificación byte a byte de ct_p32_trailing.txt (96 bytes, salt b45a5e3d827593ca)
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

# Control 3: Decodificación de M91 a partir de VIC149
vic_table_32 = {
    '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
    '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
    '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}
p32_trail = res_p32["pt_unpadded"][1986:]
vic_149_digits = p32_trail[4:153].decode('ascii')
assert len(vic_149_digits) == 149

# Decodificar con VIC
m91_decoded = []
i = 0
while i < len(vic_149_digits):
    d = vic_149_digits[i]
    if d in ('1', '4'):
        d2 = vic_149_digits[i:i+2]
        m91_decoded.append(vic_table_32.get(d2, '?'))
        i += 2
    else:
        m91_decoded.append(vic_table_32.get(d, '?'))
        i += 1

M91 = "".join(m91_decoded)
assert len(M91) == 91
assert M91 == "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
print(f"  [CONTROL 3] Decodificación de M91 verificada al 100% (len=91 chars):")
print(f"              '{M91[:40]}...{M91[-20:]}'")

# Control 4: Verificación de direcciones on-chain de HALF y LUCY
addr_half = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr_lucy = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
assert HASH160_HALF.hex() == "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
assert HASH160_LUCY.hex() == "4bc468447fe1b048ad030a2f9a125478eabc4ed6"
print(f"  [CONTROL 4] Direcciones e identidades on-chain de HALF y LUCY verificadas:")
print(f"              - HALF: {addr_half} (hash160: {HASH160_HALF.hex()[:16]}...)")
print(f"              - LUCY: {addr_lucy} (hash160: {HASH160_LUCY.hex()[:16]}...)")

# Control 5: Reconstrucción byte a byte de ct_p32_trailing
assert len(ct_p32_trail) == 96
assert ct_p32_trail[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 5] ct_p32_trailing.txt verificado (96 bytes, salt b45a5e3d827593ca)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: CRIPTOANÁLISIS DE GATE 1 (P32_TRAILING)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CLAVES Y DERIVACIONES DE M91, HALF Y LUCY")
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

# --- A. Familia M91: Texto Completo, Subfrases y Variantes Gramaticales ---
m91_english_spaced = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
m91_variants = [
    M91,
    M91.lower(),
    m91_english_spaced,
    m91_english_spaced.lower(),
    m91_english_spaced.capitalize(),
    # Frases canónicas internas
    "IN CASE YOU MANAGE TO CRACK THIS",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF",
    "AND THEY ALSO NEED FUNDS TO LIVE",
    "THE PRIVATE KEYS",
    "BELONG TO HALF AND BETTER HALF",
    "HALF AND BETTER HALF",
    "NEED FUNDS TO LIVE",
    "CRACK THIS",
    "PRIVATE KEYS",
    "HALF AND LUCY",
    "BETTER HALF",
    "FUNDS TO LIVE",
    "HALF",
    "BETTERHALF",
    "LUCY",
    # Versiones sin espacios
    "incaseyoumanagetocrackthis",
    "theprivatekeysbelongtohalfandbetterhalf",
    "andtheyalsoneedfundstolive",
    "theprivatekeys",
    "belongtohalfandbetterhalf",
    "halfandbetterhalf",
    "needfundstolive",
    "crackthis",
    "privatekeys",
    "halfandlucy",
    "betterhalf",
    "fundstolive"
]

for mv in m91_variants:
    add_cand(mv)

# Las 7 contraseñas entrelazadas de 13 caracteres de M91 (7 x 13 = 91)
p_13 = [M91[i*13:(i+1)*13] for i in range(7)]
for p in p_13:
    add_cand(p)
    add_cand(p.lower())

# Concatenaciones de a pares de las 7 piezas
for i in range(len(p_13)):
    for j in range(len(p_13)):
        if i != j:
            add_cand(p_13[i] + p_13[j])
            add_cand((p_13[i] + p_13[j]).lower())

# Los 13 escalones triangulares (13..1 -> T13 = 91)
steps = []
cur = 0
for step_len in range(13, 0, -1):
    steps.append(M91[cur:cur+step_len])
    cur += step_len

for st in steps:
    add_cand(st)
    add_cand(st.lower())

# Ventanas deslizantes de 16, 24, 32 y 64 caracteres sobre M91
for w in [16, 24, 32, 64]:
    for off in range(len(M91) - w + 1):
        win = M91[off:off+w]
        add_cand(win)
        add_cand(win.lower())

# --- B. Familia Identidades On-Chain y Vanity de HALF y LUCY ---
half_lucy_tokens = [
    addr_half,
    addr_lucy,
    addr_half + addr_lucy,
    addr_lucy + addr_half,
    f"{addr_half}:{addr_lucy}",
    f"{addr_half}_{addr_lucy}",
    f"{addr_half} {addr_lucy}",
    f"{addr_lucy}:{addr_half}",
    f"{addr_lucy}_{addr_half}",
    f"{addr_lucy} {addr_half}",
    # Vanity prefixes
    "1GSMG1",
    "17ucy1",
    "GSMG1",
    "7ucy1",
    "1GSMG",
    "17ucy",
    # Hash160 hex
    HASH160_HALF.hex(),
    HASH160_LUCY.hex(),
    HASH160_HALF.hex() + HASH160_LUCY.hex(),
    HASH160_LUCY.hex() + HASH160_HALF.hex(),
    # Nombres históricos
    "halfinney",
    "hal_finney",
    "hal",
    "lucy",
    "half_and_lucy",
    "half_betterhalf",
    "half_and_better_half",
    "wederhelft", # Better half en holandés
    "de_wederhelft"
]

for hl in half_lucy_tokens:
    add_cand(hl)
    add_cand(hl.lower())
    add_cand(hl.upper())

# Operaciones XOR y sumas de Hash160 en bytes crudos (20 bytes) y padding a 32 bytes
h160_xor = bytes([a ^ b for a, b in zip(HASH160_HALF, HASH160_LUCY)])
add_cand(h160_xor.hex())
# Evaluar en SECP si extendido a 32 bytes con ceros
evaluar_secp(h160_xor + b"\x00" * 12, "h160_xor_pad0")
evaluar_secp(b"\x00" * 12 + h160_xor, "h160_xor_pre0")

# --- C. Familia Sad Board y Piezas de Ajedrez ---
chess_tokens = [
    # Claves del tablero Sad
    "FUBCDORALETHIN",
    "NGKYMVPSJQZXW",
    "FUBCDORALETHINGKYMVPSJQZXW",
    "FUBCDORA",
    "NGKYMVPS",
    "LETHINGKYMVPS",
    "JQZXW",
    # Vectores suma y resta
    "salapjgs",
    "sorertci",
    "salapjgsuusee",
    "sorertcicoukm",
    # Frases del verso de ajedrez
    "Raising the stakes without extra chances of winning",
    "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "raisingthestakeswithoutextrachancesofwinning",
    "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "fubcdking",
    "oraclequeen",
    "fubcd-king",
    "oracle-queen",
    "thingkymvps",
    "thingky mvps",
    "sad board",
    "sadboard",
    "aswideasthefirstoneseen",
    # Movimientos de jaque mate
    "Rc6",
    "Rc6#",
    "Rg6c6",
    "Rg6c6#",
    "Rxc6",
    "Rxc6#",
    "Qc6",
    "Ke1",
    "Qd1",
    "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
]

for ch in chess_tokens:
    add_cand(ch)
    add_cand(ch.lower())
    add_cand(ch.upper())

# --- D. Familia Cadena Acumulativa de Fases Anteriores ---
p1_ans = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
p2_ans = "causality"
p3_ans = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
h_p1 = hashlib.sha256(p1_ans.encode('ascii')).hexdigest()
h_p2 = hashlib.sha256(p2_ans.encode('ascii')).hexdigest()
h_p32 = hashlib.sha256(p3_ans.encode('ascii')).hexdigest()

chain_tokens = [
    p1_ans,
    p2_ans,
    p3_ans,
    f"{p1_ans}{p2_ans}",
    f"{p2_ans}{p3_ans}",
    f"{p1_ans}{p2_ans}{p3_ans}",
    f"{p2_ans}_{p3_ans}",
    f"{p1_ans}_{p2_ans}_{p3_ans}",
    h_p1,
    h_p2,
    h_p32,
    f"{h_p1}{h_p2}",
    f"{h_p2}{h_p32}",
    f"{h_p1}{h_p2}{h_p32}",
    f"{h_p2}_{h_p32}",
    # Acoplamiento de Phase 3.2 con M91
    f"{p2_ans}{M91}",
    f"{p3_ans}{M91}",
    f"{p2_ans}_{M91}",
    f"{p3_ans}_{M91}",
    f"{p2_ans.lower()}{M91.lower()}",
    f"{p3_ans.lower()}{M91.lower()}"
]

for ct in chain_tokens:
    add_cand(ct)

# --- E. Familia Terminal DESK, #FEFEFE y tail_64 ---
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"
assert len(tail_64) == 64
assert "DESK" in tail_64
desk_tokens = [
    "DESK",
    "desk",
    "CIV",
    "104",
    "FEFEFE",
    "fefefe",
    "#FEFEFE",
    "#fefefe",
    "FEFEFE104",
    "fefefe104",
    "desk104",
    "CIV104",
    "terminal_desk",
    "74",
    "47",
    "(7,4)",
    "(4,7)",
    tail_64,
    tail_64.lower(),
    tail_64[:32],
    tail_64[32:],
    tail_64[:32].lower(),
    tail_64[32:].lower()
]

for dt in desk_tokens:
    add_cand(dt)

# Modulación cruzada de las palabras clave con directivas de terminal
moduladores = ["", "\n", "enter", "enter\n", ":", " "]
for k in ["M91", "HALF", "LUCY", "DESK", "CAUSALITY", "SALVATION", "THIS"]:
    for d in ["enter", "thispassword", "ourfirsthintisyourlastcommand", "anstoo", "shabef"]:
        add_cand(f"{k}{d}")
        add_cand(f"{d}{k}")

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
    
    # Derivaciones de digest bajo la Ley Universal shabef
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
            
            # 1. Probar prioritariamente en ct_p32_trailing (96B) [GATE 1]
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext (64B): {res_trail['pt_unpadded']}")
            
            # Evaluar SECP en los 64 bytes planos de p32_trailing si descifra
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 2. Probar en ct_salphaseion (96B) [GATE 2]
            res_salph = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res_salph and res_salph["valid_pad"] and res_salph["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res_salph["racha"], res_salph["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_salph['racha']}")
                print(f"    Plaintext (64B): {res_salph['pt_unpadded']}")
            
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
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.45",
    "descripcion": "Criptoanálisis de Gate 1 (ct_p32_trailing.txt) y Derivaciones de M91, HALF y LUCY",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_p32": len(hits_p32),
    "hits_salphaseion": len(hits_salph),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_45_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_45_results.json'}")
