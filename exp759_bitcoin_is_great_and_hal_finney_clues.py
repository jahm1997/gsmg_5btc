#!/usr/bin/env python3
"""
Exp 759: Testing 'bitcoin is great!' and Hal Finney Legacy Clues.

Hypothesis:
The user proposed:
1. "bitcoin is great!" - encoded in binary, numbers, reversed, or concatenated.
2. Hal Finney connection ("half and better half" -> "Hal F. and Fran Finney"):
   - "Running bitcoin" (the historic first Bitcoin tweet on 10 Jan 2009)
   - "Hal Finney", "Fran Finney"
   - "Bitcoin and me"
   - "RPOW"
   - Reversal, hex, binary, and concatenation with soup tokens (enter, anstoo, thispassword, salvation, yinyang).

Protocol Strict-Compliance:
- Mandatory positive controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Targets: ct_salphaseion.txt (80B), ct_p32_trailing.txt (80B), ct_cosmic.txt (1328B).
- Evaluates EVP (sha256, md5) and PBKDF2 (10000 iterations).
"""

import os
import sys
import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
import gsmg_oracle

print("=" * 80)
print("EXPERIMENTO 759: 'bitcoin is great!' Y EL HOMENAJE HISTÓRICO A HAL FINNEY")
print("=" * 80)

# ---------------------------------------------------------------------------
# 1. CONTROLES POSITIVOS OBLIGATORIOS (2/2)
# ---------------------------------------------------------------------------
print("\n[+] 1. Verificando Controles Positivos Obligatorios...")
candados_control = {}
with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
    candados_control["p2"] = base64.b64decode(b"".join(f.read().split()))
with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
    candados_control["p32"] = base64.b64decode(b"".join(f.read().split()))

# Control P2: sha256("causality").hexdigest()
pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and res_p2["tipo"] == "ASCII_TEXT" and len(res_p2["pt"]) == 648, "FALLO CONTROL P2"
print(f"  [CONTROL P2 PASS] Len: {len(res_p2['pt'])}B | Tipo: {res_p2['tipo']}")

# Control P32: sha256("jacquefresco...").hexdigest()
pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, "FALLO CONTROL P32"
print(f"  [CONTROL P32 PASS] Len: {len(res_p32['pt'])}B | Tipo: {res_p32['tipo']}")
print("[+] CONTROLES POSITIVOS: 2/2 PASS 100% OK.")

# ---------------------------------------------------------------------------
# 2. DEFINICIÓN DEL CATÁLOGO DE CANDIDATOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Ensamblando variantes de 'bitcoin is great!' y Hal Finney...")

candidatos_set = set()

def agregar(val):
    if not val:
        return
    if isinstance(val, str):
        b = val.encode("utf-8")
    else:
        b = val
    candidatos_set.add(b)
    # Hex
    try:
        candidatos_set.add(b.hex().encode("ascii"))
    except:
        pass
    # Printable case variants
    try:
        s = b.decode("utf-8")
        if s.isprintable() and len(s) > 0:
            candidatos_set.add(s.lower().encode("utf-8"))
            candidatos_set.add(s.upper().encode("utf-8"))
            candidatos_set.add(s.title().encode("utf-8"))
    except:
        pass
    # Pre-hashing (shabef = sha256 before KDF)
    try:
        h = hashlib.sha256(b).hexdigest().encode("ascii")
        d = hashlib.sha256(b).digest()
        candidatos_set.add(h)
        candidatos_set.add(d)
        # Doble sha256 (OP_HASH256)
        candidatos_set.add(hashlib.sha256(d).hexdigest().encode("ascii"))
        candidatos_set.add(hashlib.sha256(d).digest())
    except:
        pass

# --- CATEGORÍA 1: 'bitcoin is great!' ---
big_variants = [
    "bitcoin is great!",
    "bitcoin is great",
    "bitcoinisgreat!",
    "bitcoinisgreat",
    "Bitcoin is great!",
    "Bitcoin is great",
    "BITCOIN IS GREAT!",
    "BITCOIN IS GREAT",
    "Bitcoin is Great!",
    "Bitcoin is Great",
    # Reversed
    "bitcoin is great!"[::-1],
    "bitcoin is great"[::-1],
    "bitcoinisgreat!"[::-1],
    "bitcoinisgreat"[::-1],
    "Bitcoin is great!"[::-1],
    "Bitcoin is great"[::-1],
    "BITCOIN IS GREAT!"[::-1],
]

for v in big_variants:
    agregar(v)
    # Binary representation (8 bits per char)
    b_str = "".join(f"{ord(c):08b}" for c in v)
    agregar(b_str)
    # Binary as raw bytes
    try:
        b_bytes = bytes(int(b_str[i:i+8], 2) for i in range(0, len(b_str), 8))
        agregar(b_bytes)
    except:
        pass
    # Decimal representation
    try:
        dec_str = "".join(str(ord(c)) for c in v)
        agregar(dec_str)
    except:
        pass
    # Base64
    agregar(base64.b64encode(v.encode("utf-8")))

# --- CATEGORÍA 2: HAL FINNEY Y SUS CITAS HISTÓRICAS ---
hal_variants = [
    # El tweet histórico del 10 de enero de 2009
    "Running bitcoin",
    "running bitcoin",
    "runningbitcoin",
    "Running Bitcoin",
    "RUNNING BITCOIN",
    "Running bitcoin"[::-1],
    "running bitcoin"[::-1],
    "runningbitcoin"[::-1],
    
    # Nombre
    "Hal Finney",
    "hal finney",
    "halfinney",
    "HAL FINNEY",
    "Harold Thomas Finney II",
    "Harold Thomas Finney",
    "Harold Finney",
    "Hal",
    "hal",
    "Hal F.",
    "Hal F",
    "hal f",
    
    # Pareja Hal y Fran ("half and better half")
    "Fran Finney",
    "fran finney",
    "franfinney",
    "Fran",
    "fran",
    "Hal and Fran",
    "hal and fran",
    "halandfran",
    "Hal and Fran Finney",
    "hal and fran finney",
    "halandfranfinney",
    "Hal Finney and Fran Finney",
    "hal finney and fran finney",
    "halfinneyandfranfinney",
    "Hal and better half",
    "hal and better half",
    "halandbetterhalf",
    "Hal Finney and better half",
    "hal finney and better half",
    "half and better half",
    "halfandbetterhalf",
    
    # Textos y proyectos de Hal Finney
    "Bitcoin and me",
    "bitcoin and me",
    "bitcoinandme",
    "Bitcoin and me (Hal Finney)",
    "RPOW",
    "rpow",
    "Reusable Proofs of Work",
    "reusable proofs of work",
    "reusableproofsofwork",
    "PGP 2.0",
    "pgp 2.0",
    "pgp2.0",
    "Phil Zimmermann and Hal Finney",
    "Alcor",
    "alcor",
    "Alcor Life Extension Foundation",
    "block 70",
    "block 170",
    "ten coins",
    "10 coins",
    "10 BTC",
    "first transaction",
    "the first transaction"
]

for v in hal_variants:
    agregar(v)
    b_str = "".join(f"{ord(c):08b}" for c in v)
    agregar(b_str)

# --- CATEGORÍA 3: CONCATENACIONES CON TOKENS DE LA SOPA Y SALVATION ---
soup_tokens = [
    "enter",
    "\n",
    "thispassword",
    "salvation",
    "yinyang",
    "ourfirsthintisyourlastcommand",
    "anstoo",
    "479484",
    "6108766549978798108108736759668",
    "reinserting the prime basics",
    "ciaobellao",
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
]

key_bases = [
    "bitcoin is great!",
    "bitcoin is great",
    "Running bitcoin",
    "running bitcoin",
    "Hal Finney",
    "hal finney",
    "half and better half",
    "hal and better half",
    "hal and fran"
]

for kb in key_bases:
    for tok in soup_tokens:
        # kb + tok
        agregar(f"{kb}{tok}")
        agregar(f"{kb} {tok}")
        agregar(f"{kb}\n{tok}")
        # tok + kb
        agregar(f"{tok}{kb}")
        agregar(f"{tok} {kb}")

# --- CATEGORÍA 4: RECETA CÓSMICA CON HAL FINNEY ---
ybp = "479484"
msl = "6108766549978798108108736759668"
lw = "reinsertingtheprimebasics"

for yin in ["Running bitcoin", "running bitcoin", "Hal Finney", "hal finney", "bitcoin is great!", "half and better half"]:
    agregar(f"{ybp}{msl}{lw}{yin}")
    agregar(f"{ybp} {msl} {lw} {yin}")

candidatos_finales = sorted(list(candidatos_set))
print(f"[+] Total de candidatos únicos ensamblados: {len(candidatos_finales)}")

# ---------------------------------------------------------------------------
# 3. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO OPENSSL EVP (sha256 + md5)
# ---------------------------------------------------------------------------
print("\n[+] 3. Ejecutando Barrido Criptográfico EVP (sha256 + md5)...")
hits_evp = []
total_evp = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name} contra {len(candidatos_finales)} candidatos...")
    for pw_b in candidatos_finales:
        for kdf in ["sha256", "md5"]:
            total_evp += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits_evp.append({
                    "candado": c_name,
                    "password": pw_b[:50],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n" + "!" * 80)
                print(f"[EVP HIT DESCUBIERTO] {c_name} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"Password: {pw_b}")
                print(f"Texto Plano Completo:\n{res['pt']}")
                print("!" * 80 + "\n")

print(f"[+] Evaluaciones EVP completadas: {total_evp} | Hits: {len(hits_evp)}")

# ---------------------------------------------------------------------------
# 5. BARRIDO CRIPTOGRÁFICO PBKDF2 (10,000 iteraciones)
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico PBKDF2 (10,000 iteraciones)...")
hits_pbkdf2 = []
total_pbkdf2 = 0

for c_name, ct_bytes in targets:
    salt = ct_bytes[8:16]
    ciphertext = ct_bytes[16:]
    print(f"  -> PBKDF2 sobre {c_name}...")
    for pw_b in candidatos_finales:
        derived = hashlib.pbkdf2_hmac("sha256", pw_b, salt, 10000, 48)
        key = derived[:32]
        iv = derived[32:48]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        total_pbkdf2 += 1
        
        pad_len = pt[-1]
        if 1 <= pad_len <= 16:
            if pt[-pad_len:] == bytes([pad_len]) * pad_len:
                unpadded = pt[:-pad_len]
                racha = gsmg_oracle.racha_imprimible(unpadded)
                if racha >= 16:
                    hits_pbkdf2.append((c_name, pw_b, unpadded, racha))
                    print(f"\n" + "!" * 80)
                    print(f"[PBKDF2 HIT DESCUBIERTO] {c_name} | Racha: {racha}")
                    print(f"Password: {pw_b}")
                    print(f"Texto Plano:\n{unpadded}")
                    print("!" * 80 + "\n")

print(f"[+] Evaluaciones PBKDF2 completadas: {total_pbkdf2} | Hits: {len(hits_pbkdf2)}")

# ---------------------------------------------------------------------------
# 6. BALANCE FINAL
# ---------------------------------------------------------------------------
total_operaciones = total_evp + total_pbkdf2
print("\n" + "=" * 80)
print(f"BALANCE FINAL EXPERIMENTO 759:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
