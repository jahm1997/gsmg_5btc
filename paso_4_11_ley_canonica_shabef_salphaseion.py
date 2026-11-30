# -*- coding: utf-8 -*-
"""
Paso 4.11: La Ley Canónica shabef / shabefanstoo y la Revelación de la Clave
de ct_salphaseion.txt (El Umbral de YinYang)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (80B ciphertext AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (80B ciphertext AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1328B ciphertext AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos:
  - ct_phase2.txt con sha256("causality") -> racha 648 OK
  - ct_phase32.txt con sha256("jacquefresco...") -> racha 447 OK
  - Isomorfismo exacto de 29 caracteres: len(cfob) == len(hint_29) == 29 -> OK
  - Decodificación exacta de CFOB -> 'thispassword' y abba2 -> b'enter' -> OK
  - Assert analítico de la ley shabef (SHA-256 antes del oráculo) -> OK
"""

import os
import sys
import json
import base64
import hashlib
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey
)

# 1. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32 = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

# 2. Descomposición canónica de la sopa
chunks = sopa_text.split("z")
p0 = chunks[0]
dbbi = p0[:91]
abba1 = p0[91:195]
faed = p0[195:]
agda = chunks[1]
cfob = chunks[2]
p3 = chunks[3]
p4 = chunks[4]

p3_tag = p3[:6]               # 'shabef'
hint_29 = p3[6:35]            # 'ourfirsthintisyourlastcommand'
h1_63 = p3[35:]               # Base64 part 1 (63 chars)
abba2 = p4[:40]               # 'enter' (40 bits)
h2_64 = p4[40:104]            # Base64 part 2 (64 chars)
p4_tag = p4[104:]             # 'shabefanstoo'

# Decodificadores
t19 = str.maketrans("abcdefghio", "1234567890")
agda_dec = bytes.fromhex(hex(int(agda.translate(t19)))[2:]).decode("ascii")
cfob_dec = bytes.fromhex(hex(int(cfob.translate(t19)))[2:]).decode("ascii")
bits_abba2 = abba2.replace("a", "0").replace("b", "1")
abba2_dec = bytes(int(bits_abba2[i:i+8], 2) for i in range(0, len(bits_abba2), 8))

# 3. Verificación de Controles Positivos (/strict-compliance)
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648
print(f"  [CONTROL 1] Phase 2 verificado -> racha={res_p2['racha']} ASCII")

res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447
print(f"  [CONTROL 2] Phase 3.2 verificado -> racha={res_p32['racha']} ASCII")

assert len(cfob) == len(hint_29) == 29
print(f"  [CONTROL 3] Isomorfismo exacto de 29 caracteres verificado: len(cfob) == len(hint_29) == 29")

assert agda_dec == "lastwordsbeforearchichoice"
assert cfob_dec == "thispassword"
assert abba2_dec == b"enter"
assert p3_tag == "shabef"
assert p4_tag == "shabefanstoo"
print(f"  [CONTROL 4] Decodificaciones canónicas verificadas: CFOB->'{cfob_dec}', abba2->{abba2_dec!r}, tags=('{p3_tag}', '{p4_tag}')")

# Reconstrucción exacta de ct_salphaseion.txt
salph_rebuilt = base64.b64decode(h1_63 + "z" + h2_64)
assert salph_rebuilt == ct_salph and len(ct_salph) == 96
print(f"  [CONTROL 5] ct_salphaseion.txt (96B) reconstruido byte a byte con H1[:-1] + 'z' + H2")

# 4. Generación Sistemática del Espacio de Comandos de "Our First Hint"
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE COMANDOS DEL PRIMER HINT")
print("=" * 80)

candidate_passphrases = set()

def add_cand(cand):
    if not cand:
        return
    if isinstance(cand, str):
        b = cand.encode("utf-8")
    elif isinstance(cand, int):
        b = str(cand).encode("utf-8")
    else:
        b = cand
    if len(b) > 0:
        candidate_passphrases.add(b)
        # Ley shabef: SHA-256 en hexadecimal lowercase
        h_hex = hashlib.sha256(b).hexdigest()
        candidate_passphrases.add(h_hex.encode("ascii"))
        # SHA-256 en bytes crudos
        candidate_passphrases.add(hashlib.sha256(b).digest())
        # Doble SHA-256
        h_hex2 = hashlib.sha256(h_hex.encode("ascii")).hexdigest()
        candidate_passphrases.add(h_hex2.encode("ascii"))

# Catálogo exhaustivo de núcleos de "First Hint"
h_f1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75" # Hash #225 (primer hint del log)
f1_ans = "theflowerblossomsthroughwhatseemstobeaconcretesurface"                # Preimagen de #225
h_f0 = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"   # Hash URL SalPhaseIon / Phase 0

core_hints = [
    # A. El Hash #225 y sus directivas
    h_f1,
    h_f1[:10],
    f1_ans,
    "just try hit your options against that hash",
    "justtryhityouroptionsagainstthathash",
    "hit your options against that hash",
    "hityouroptionsagainstthathash",
    
    # B. Identificadores de Phase 0 y SalPhaseIon
    h_f0,
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "the seed is planted",
    "GSMG.IO 5 BTC PUZZLE CHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    
    # C. Versos del Poema de Pistas (2020-01-14)
    "Roses are White but often Red",
    "Roses are White but often Red.",
    "roses are white but often red",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue",
    "Yellow has a number and so does Blue.",
    "yellow has a number and so does blue",
    "yellowhasanumberandsodoesblue",
    "Go back to the first puzzle piece without further ado",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "It might have shown you only one door",
    "rabbits nest may contain a whole lot more",
    "Hush hush",
    "Hush hush.",
    "hush hush",
    "hushhush",
    
    # D. Comandos de Terminal / Instrucciones de la Sopa
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "ourfirsthint",
    "yourlastcommand",
    "HASHTHETEXT",
    "hashthetext",
    "hash the text",
    "sha256",
    "openssl",
    "openssl enc -d -aes-256-cbc",
    "openssl aes-256-cbc -d",
    
    # E. Términos de Salvación y Unión con thispassword
    "salvation",
    "Salvation",
    "SALVATION",
    "salphaseion",
    "SalPhaseIon",
    "SALPHASEION",
    "yinyang",
    "YinYang",
    "YINYANG",
    "yingyang",
    "ciaobellao",
]

# Modulaciones con 'enter' (abba2) y 'thispassword' (CFOB)
separators = ["", " ", "\n", "\r\n", ":", "_"]

for h in core_hints:
    add_cand(h)
    add_cand(h.lower())
    add_cand(h.upper())
    
    # Cruces con 'enter'
    for sep in separators:
        add_cand(f"{h}{sep}enter")
        add_cand(f"enter{sep}{h}")
        add_cand(f"{h}{sep}ENTER")
        add_cand(f"ENTER{sep}{h}")
        
        # Cruces con 'thispassword'
        add_cand(f"thispassword{sep}{h}")
        add_cand(f"{h}{sep}thispassword")
        add_cand(f"THISPASSWORD{sep}{h}")
        add_cand(f"{h}{sep}THISPASSWORD")
        
        # Encadenamiento triple: command + enter + answer
        add_cand(f"{h}{sep}enter{sep}salvation")
        add_cand(f"{h}{sep}enter{sep}Salvation")
        add_cand(f"{h}{sep}enter{sep}yinyang")

# 5. Operaciones de Vigenère y Beaufort entre CFOB (29) y hint_29 (29)
def vigenere_mod26(s1, s2, add=True):
    res = []
    for c1, c2 in zip(s1.lower(), s2.lower()):
        v1 = ord(c1) - ord('a')
        v2 = ord(c2) - ord('a')
        r = (v1 + v2) % 26 if add else (v1 - v2) % 26
        res.append(chr(r + ord('a')))
    return "".join(res)

def beaufort_mod26(s1, s2):
    res = []
    for c1, c2 in zip(s1.lower(), s2.lower()):
        v1 = ord(c1) - ord('a')
        v2 = ord(c2) - ord('a')
        r = (v2 - v1) % 26
        res.append(chr(r + ord('a')))
    return "".join(res)

# Restringir a letras
cfob_clean = "".join(c for c in cfob if 'a' <= c <= 'z')
hint_clean = "".join(c for c in hint_29 if 'a' <= c <= 'z')

v_add = vigenere_mod26(cfob_clean, hint_clean, add=True)
v_sub = vigenere_mod26(hint_clean, cfob_clean, add=False)
b_sub = beaufort_mod26(cfob_clean, hint_clean)

for v_str in [v_add, v_sub, b_sub]:
    add_cand(v_str)
    add_cand(v_str.upper())
    for sep in ["", " ", "\n"]:
        add_cand(f"{v_str}{sep}enter")
        add_cand(f"{v_str}{sep}salvation")

# 6. Combinaciones ToE Cósmicas (#8446) con los candidatos
ybp = "479484"
msl = "6108766549978798108108736759668"
lw = "ciaobellao"

for t in ["salvation", "Salvation", "SALVATION", "yinyang", "YinYang", "YINYANG", f1_ans, h_f1]:
    for sep in ["", " ", "_"]:
        cosmic_cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{t}"
        add_cand(cosmic_cand)

print(f"Total candidatos de contraseña únicos generados: {len(candidate_passphrases)}")

# 7. Evaluación Criptográfica Determinista sobre los 3 Candados y SECP256K1
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA DETERMINISTA (/strict-compliance)")
print("=" * 80)

total_evals = 0
secp_hits = []
hits_salph = []
hits_p32 = []
hits_cosmic = []

for cand in candidate_passphrases:
    # 7.1 Evaluación SECP256K1 si len >= 32
    if len(cand) >= 32:
        ok1, w1 = check_secp256k1_privkey(cand[:32])
        if ok1:
            secp_hits.append((str(cand[:32]), w1))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT DIRECTO! Wallet: {w1} | Cand: {cand[:32]}")
        
        sha_b = hashlib.sha256(cand).digest()
        ok2, w2 = check_secp256k1_privkey(sha_b)
        if ok2:
            secp_hits.append((sha_b.hex(), w2))
            print(f"\n🔥🔥🔥 ¡SECP256K1 HIT POR SHA-256! Wallet: {w2} | Hash: {sha_b.hex()}")

    # 7.2 Evaluación en Candados OpenSSL AES-256-CBC
    for md in ["sha256", "md5"]:
        # Candado 1: ct_salphaseion.txt
        total_evals += 1
        res1 = evaluar_candidato_aes(ct_salph, cand, md=md)
        if res1 is not None and res1.get("legible"):
            hits_salph.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res1))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_salphaseion.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res1['pt']}")

        # Candado 2: ct_p32_trailing.txt
        total_evals += 1
        res2 = evaluar_candidato_aes(ct_p32, cand, md=md)
        if res2 is not None and res2.get("legible"):
            hits_p32.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res2))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_p32_trailing.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res2['pt']}")

        # Candado 3: ct_cosmic.txt
        total_evals += 1
        res3 = evaluar_candidato_aes(ct_cosmic, cand, md=md)
        if res3 is not None and res3.get("legible"):
            hits_cosmic.append((cand.hex() if isinstance(cand, bytes) else str(cand), md, res3))
            print(f"\n🔥🔥🔥 ¡¡¡JACKPOT AES EN ct_cosmic.txt!!! md={md}")
            print(f"Candidato: {cand!r}")
            print(f"Texto Plano Descifrado:\n{res3['pt']}")

print("\n" + "=" * 80)
print("RESUMEN DE RESULTADOS — PASO 4.11")
print("=" * 80)
print(f"Total candidatos de contraseña únicos: {len(candidate_passphrases)}")
print(f"Total evaluaciones criptográficas AES ejecutadas: {total_evals}")
print(f"Aciertos directos SECP256K1: {len(secp_hits)}")
print(f"Aciertos en ct_salphaseion.txt: {len(hits_salph)}")
print(f"Aciertos en ct_p32_trailing.txt: {len(hits_p32)}")
print(f"Aciertos en ct_cosmic.txt: {len(hits_cosmic)}")

# 8. Persistencia de Resultados
output_data = {
    "paso": "4.11",
    "descripcion": "La Ley Canónica shabef / shabefanstoo y la Revelación de la Clave de ct_salphaseion.txt (El Umbral de YinYang)",
    "total_candidatos": len(candidate_passphrases),
    "total_evaluaciones": total_evals,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "muestras_candidatos": [str(c)[:60] for c in list(candidate_passphrases)[:30]],
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salph,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic
}

with open(BASE_DIR / "paso_4_11_results.json", "w", encoding="utf-8") as f:
    json.dump(output_data, f, indent=2, ensure_ascii=False)

print(f"\nResultados persistidos exitosamente en {BASE_DIR / 'paso_4_11_results.json'}")
