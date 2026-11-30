#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 115: Asalto Total y Concentrado a salph_inner (ct_salphaseion.txt)
-------------------------------------------------------------------------------
Oráculo: OpenSSL AES-256-CBC, Salted__, salt 3ab585348552415d, 80 B ciphertext (64 B plaintext).
Objetivo: Desbloquear el texto plano que contiene la revelación de YINYANG.

Familias de ataque:
1. "Our first hint is your last command" (todas las combinaciones de primeros hints y últimos comandos)
2. "shabef anstoo" (hashes de todas las respuestas anteriores: Architect, VIC, Phase 3.2, Phase 3, Decentraland)
3. La gramática de SalPhaseIon: lastwordsbeforearchichoice + thispassword + enter
4. Triangulación del conejo: Ojo (104) - Pata (64) = 40 (enter), firma "jb", RAB stream
5. Vigenère / Beaufort del RAB stream contra claves Matrix
"""

import os, hashlib, base64, itertools
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, 'r', encoding='utf-8') as f:
        data = f.read().strip()
    return base64.b64decode(data)

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")

hits = []

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    for md in ["md5", "sha256"]:
        res = evaluar_candidato_aes(oracle_ct, passphrase_bytes, md=md)
        if res and res.get("valido"):
            msg = f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉\n" \
                  f"Passphrase: {passphrase_bytes}\n" \
                  f"Resultado gsmg_oracle: {res}\n"
            print(msg)
            hits.append(msg)
            return True
    return False

print("=== INICIANDO EXPERIMENTO 115: ASALTO TOTAL A SALPH_INNER ===")

candidates = set()

# -------------------------------------------------------------
# FRENTE 1: "our first hint is your last command"
# -------------------------------------------------------------
first_hints = [
    "theseedisplanted",
    "the seed is planted",
    "The seed is planted",
    "The seed is planted.",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "Roses are White, Violets are Blue. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White, Violets are Blue.",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "rabbits nest may contain a whole lot more",
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    "Hush hush.", "Hush hush", "hush hush", "hushhush",
    "firstpuzzlepiece", "thefirstpuzzlepiece", "puzzlepiece",
]

last_commands = [
    "hashthetext", "HASH THE TEXT", "HASHTHETEXT", "hash the text",
    "sha256", "sha256sum", "openssl",
    "enter", "ENTER",
    "gobacktothefirstpuzzlepiece", "go back to the first puzzle piece",
    "beware", "BEWARE",
    "hushhush", "Hush hush",
]

# Hashes of first hints (representing "hash our first hint")
for fh in first_hints:
    candidates.add(fh)
    candidates.add(hashlib.sha256(fh.encode('utf-8')).hexdigest())
    candidates.add(hashlib.sha256(fh.encode('utf-8')).digest().hex())
    candidates.add(hashlib.md5(fh.encode('utf-8')).hexdigest())
    # Combinaciones directas hint + command
    for lc in last_commands:
        candidates.add(f"{fh}{lc}")
        candidates.add(f"{fh} {lc}")
        candidates.add(f"{lc}{fh}")
        candidates.add(f"{lc} {fh}")

# -------------------------------------------------------------
# FRENTE 2: "shabef anstoo" (Answers of previous phases)
# -------------------------------------------------------------
prev_answers = [
    # Phase 3.2 VIC decoded string:
    "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE",
    "the private keys belong to half and better half and they also need funds to live",
    "HALF AND BETTER HALF", "half and better half", "halfandbetterhalf",
    "BETTER HALF", "better half", "betterhalf",
    # Architect terminal words:
    "CIAO BELLA O", "CIAO BELLA", "ciao bella o", "ciao bella", "ciaobellao", "ciaobella",
    "THE ONE", "the one", "theone", "THEONE",
    "I REALLY HOPE YOU'RE THE ONE. CIAO BELLA. O",
    "i really hope you're the one. ciao bella. o",
    "WORTH HUNDRED FOURTY OF THE INVESTMENT",
    "worth hundred fourty of the investment",
    "hundredfourty", "hundred fourty",
    # Phase keys:
    "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c", # Phase 3.2 key
    "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5", # Phase 2 key
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32", # Decentraland SalPhaseIon URL
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", # Phase 1 hash
    # "anstoo" literal:
    "anstoo", "ans too", "answertoo", "answer too", "ans", "answer",
]

for pa in prev_answers:
    candidates.add(pa)
    candidates.add(hashlib.sha256(pa.encode('utf-8')).hexdigest())
    candidates.add(hashlib.md5(pa.encode('utf-8')).hexdigest())

# -------------------------------------------------------------
# FRENTE 3: La Gramática de SalPhaseIon
# -------------------------------------------------------------
soup_phrases = [
    "lastwordsbeforearchichoice thispassword enter",
    "lastwordsbeforearchichoice thispassword",
    "lastwordsbeforearchichoice",
    "thispassword enter",
    "thispassword",
    "matrixsumlist lastwordsbeforearchichoice thispassword enter",
    # With semantic values:
    "ciaobella thispassword enter",
    "theone thispassword enter",
    "ciaobella enter",
    "theone enter",
    "ciaobellao enter",
    "ciaobellathispasswordenter",
    "theonethispasswordenter",
    "ciaobellaenter",
    "theoneenter",
    # With matrixsumlist prepended:
    "6108766549978798108108736759668 ciaobella enter",
    "6108766549978798108108736759668 theone enter",
    "6108766549978798108108736759668ciaobellaenter",
]

for sp in soup_phrases:
    candidates.add(sp)
    candidates.add(hashlib.sha256(sp.encode('utf-8')).hexdigest())

# -------------------------------------------------------------
# FRENTE 4: Triangulación Anatómica del Conejo y Firma JB
# -------------------------------------------------------------
rabbit_anatomy = [
    # Anchors
    "104", "64", "40", "84", "140", "1812", "714", "0x714",
    "10464", "64104", "104-64=40", "10440",
    "RAB", "rab", "BIT", "bit", "RABBIT", "rabbit",
    "RABBIT104", "RAB104", "RAB64", "RAB1812",
    # Signature JB:
    "jb", "JB", "Jrk Bgrt", "jrkbgrt", "JRK BGRT",
    "jelle", "Jelle", "JELLE",
    "\"jb\"",
    # Hex signature \x22\x6a\x62\xe7
    "226a62e7", "e7626a22", "e7465644", "445646e7",
    # The stream extracted with abba1:
    ".RABNARVODNHUBYAXVA.KDNXUORA.CNBOA",
    "RABNARVODNHUBYAXVA.KDNXUORA.CNBOA",
    "RABNARVODNHUBYAXVAKDNXUORACNBOA",
    "rabnarvodnhubyaxvakdnxuoracnboa",
    "NARVODNHUBYAXVA", "KDNXUORA", "CNBOA",
]

for ra in rabbit_anatomy:
    candidates.add(ra)
    candidates.add(hashlib.sha256(ra.encode('utf-8')).hexdigest())

# -------------------------------------------------------------
# FRENTE 5: Beaufort / Vigenère del RAB stream con Matrix
# -------------------------------------------------------------
def beaufort_cipher(text, key):
    # Beaufort: C = (K - P) mod 26
    t_clean = [c for c in text.upper() if 'A' <= c <= 'Z']
    k_clean = [c for c in key.upper() if 'A' <= c <= 'Z']
    res = []
    for i, c in enumerate(t_clean):
        p = ord(c) - ord('A')
        k = ord(k_clean[i % len(k_clean)]) - ord('A')
        c_out = (k - p) % 26
        res.append(chr(c_out + ord('A')))
    return ''.join(res)

def vigenere_decrypt(ciphertext, key):
    # P = (C - K) mod 26
    c_clean = [c for c in ciphertext.upper() if 'A' <= c <= 'Z']
    k_clean = [c for c in key.upper() if 'A' <= c <= 'Z']
    res = []
    for i, c in enumerate(c_clean):
        c_val = ord(c) - ord('A')
        k_val = ord(k_clean[i % len(k_clean)]) - ord('A')
        p_val = (c_val - k_val) % 26
        res.append(chr(p_val + ord('A')))
    return ''.join(res)

rab_stream_clean = "RABNARVODNHUBYAXVAKDNXUORACNBOA"
for k in ["THEMATRIXHASYOU", "CIAOBELLA", "GSMG", "THEONE", "ENTER"]:
    b_out = beaufort_cipher(rab_stream_clean, k)
    v_out = vigenere_decrypt(rab_stream_clean, k)
    candidates.add(b_out)
    candidates.add(b_out.lower())
    candidates.add(v_out)
    candidates.add(v_out.lower())
    candidates.add(hashlib.sha256(b_out.encode('ascii')).hexdigest())
    candidates.add(hashlib.sha256(v_out.encode('ascii')).hexdigest())

print(f"Total candidatos consolidados para salph_inner: {len(candidates)}")

# -------------------------------------------------------------
# EJECUCIÓN DEL ATAQUE
# -------------------------------------------------------------
tested = 0
found = False

for c in sorted(candidates, key=lambda x: len(x)):
    cb = c.encode('utf-8')
    tested += 1

    # Probar en salph_inner
    if try_decrypt(salph_ct, cb, f"salph_inner: {c[:40]}"):
        found = True
        break
    
    # Probar en p32_trailing (por si p32 es la cerradura hermana)
    if try_decrypt(p32_ct, cb, f"p32_trailing: {c[:40]}"):
        found = True
        break

    # Probar versión en bytes binarios si es hex string de 64 o 32 chars
    if len(c) in (32, 64) and all(ch in "0123456789abcdefABCDEF" for ch in c):
        raw_b = bytes.fromhex(c)
        if try_decrypt(salph_ct, raw_b, f"salph_inner [raw hex]: {c[:20]}"):
            found = True
            break
        if try_decrypt(p32_ct, raw_b, f"p32_trailing [raw hex]: {c[:20]}"):
            found = True
            break

print(f"\nPruebas completadas: {tested} candidatos evaluados (x2 KDFs x2 oráculos).")
print(f"Resultado final: Encontrado = {found}")

if not found:
    print("Salph_inner continúa sellado frente a esta batería de candidatos.")
    print("Se registra para el Libro de Fallos.")

