#!/usr/bin/env python3
"""
Exp 758: Comprehensive Cross-Sweep of 'shabef ourfirsthintisyourlastcommand'
interleaved with 'enter' and 'shabef anstoo' against ct_salphaseion.txt (salph_inner).

Architecture:
In the raw soup:
  shabef ourfirsthintisyourlastcommand [Blob 1] enter [Blob 2] shabef anstoo

1. The terminal symmetry: COMMAND + ENTER + ANSWER.
   - COMMAND in {first hint poem lines, 'gobacktothefirstpuzzlepiece', 'HASHTHETEXT',
                 'theseedisplanted', 'ourfirsthintisyourlastcommand', 'fourfirsthint...',
                 'Roses are White but often Red', 'Yellow has a number and so does Blue',
                 'hush hush', 'thispassword', 'reinserting the prime basics', ...}
   - DELIMITER in {'', '\n', '\r\n', 'enter', ' ', ':', '-'}
   - ANSWER in {'anstoo', 'ans too', 'answers too', 'theseedisplanted',
                'theflowerblossomsthroughwhatseemstobeaconcretesurface',
                'causality', 'jacquefresco...', 'ciaobellao', 'salvation',
                'yinyang', 'yellowblueprimes', 'matrixsumlist', '479484',
                '6108766549978798108108736759668', M91, ...}

2. Pre-hashing ('shabef' = SHA-256 before KDF):
   - In Phase 2: pw = sha256("causality").hexdigest()
   - In Phase 3.2: pw = sha256("jacquefresco...").hexdigest()
   - We test:
     a) Raw string
     b) sha256(candidate).hexdigest()
     c) sha256(candidate).digest()
     d) sha256(sha256(candidate)).hexdigest() (double shabef)
     e) sha256(sha256(candidate)).digest()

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
print("EXPERIMENTO 758: BARRIDO ALGEBRAICO 'shabef ourfirsthint' + 'enter' + 'anstoo'")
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
# 2. DEFINICIÓN DEL CATÁLOGO DE COMANDOS Y RESPUESTAS
# ---------------------------------------------------------------------------
commands = [
    # Literal en la sopa
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "four first hint is your last command",
    
    # Líneas y frases del poema oficial 2020 (Roses are White)
    "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more. Hush hush.",
    "Roses are White but often Red. Yellow has a number and so does Blue.",
    "Roses are White but often Red",
    "Roses are White",
    "Yellow has a number and so does Blue",
    "Go back to the first puzzle piece without further ado",
    "Go back to the first puzzle piece",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more",
    "beware that the rabbits nest may contain a whole lot more",
    "the rabbits nest may contain a whole lot more",
    "Hush hush",
    
    # Normalizaciones sin espacios
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesblue",
    "rosesarewhitebutoftenred",
    "rosesarewhite",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "gobacktothefirstpuzzlepiece",
    "itmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "hushhush",
    
    # Comandos de audio y de fases
    "HASHTHETEXT",
    "hashthetext",
    "hash the text on the image",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "thispassword",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "return to the source codes",
    "returntothesourcecodes",
    "zero out",
    "zeroed out"
]

answers = [
    # Marcador literal
    "anstoo",
    "ans too",
    "answers too",
    "answertoo",
    "answer too",
    
    # Respuestas de fases previas
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "ciaobellao",
    "salvation",
    "yinyang",
    "yellowblueprimes",
    "matrixsumlist",
    
    # Valores numéricos y de tokens
    "479484",
    "479 484",
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668",
    "713",
    "7 13",
    
    # Mensaje M91 completo y fragmentos
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalf",
    
    # Respuestas acumuladas
    "theseedisplantedtheflowerblossomsthroughwhatseemstobeaconcretesurfacecausality",
    "theseedisplantedtheflowerblossomsthroughwhatseemstobeaconcretesurfacecausalityjacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
]

delimiters = [
    "",
    "\n",
    "\r\n",
    "enter",
    " ",
    ":",
    "-"
]

# ---------------------------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS
# ---------------------------------------------------------------------------
print(f"\n[+] 2. Ensamblando combinaciones de comandos ({len(commands)}) x respuestas ({len(answers)}) x delimitadores ({len(delimiters)})...")
candidatos_raw = set()

# A. Comandos aislados
for cmd in commands:
    candidatos_raw.add(cmd.encode("utf-8"))
    candidatos_raw.add(cmd.lower().encode("utf-8"))
    candidatos_raw.add(cmd.upper().encode("utf-8"))

# B. Respuestas aisladas
for ans in answers:
    candidatos_raw.add(ans.encode("utf-8"))
    candidatos_raw.add(ans.lower().encode("utf-8"))
    candidatos_raw.add(ans.upper().encode("utf-8"))

# C. Combinaciones Command + Delim + Answer
for cmd in commands:
    for ans in answers:
        for delim in delimiters:
            # Orden directo: CMD + DELIM + ANS
            comb1 = f"{cmd}{delim}{ans}"
            candidatos_raw.add(comb1.encode("utf-8"))
            candidatos_raw.add(comb1.lower().encode("utf-8"))
            
            # Orden inverso: ANS + DELIM + CMD
            comb2 = f"{ans}{delim}{cmd}"
            candidatos_raw.add(comb2.encode("utf-8"))
            candidatos_raw.add(comb2.lower().encode("utf-8"))

# D. Parejas shabef(CMD) + shabef(ANS)
for cmd in ["ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand", "HASHTHETEXT", "rosesarewhitebutoftenredyellowhasanumberandsodoesblue"]:
    h_cmd = hashlib.sha256(cmd.encode("utf-8")).hexdigest()
    d_cmd = hashlib.sha256(cmd.encode("utf-8")).digest()
    for ans in ["anstoo", "causality", "theflowerblossomsthroughwhatseemstobeaconcretesurface", "jacquefresco...", "salvation", "yinyang"]:
        h_ans = hashlib.sha256(ans.encode("utf-8")).hexdigest()
        d_ans = hashlib.sha256(ans.encode("utf-8")).digest()
        
        # Concatena hex
        candidatos_raw.add((h_cmd + h_ans).encode("ascii"))
        candidatos_raw.add((h_cmd + "\n" + h_ans).encode("ascii"))
        candidatos_raw.add((h_cmd + "enter" + h_ans).encode("ascii"))
        
        # Concatena bytes y XOR
        candidatos_raw.add(d_cmd + d_ans)
        candidatos_raw.add(bytes(a ^ b for a, b in zip(d_cmd, d_ans)))

print(f"  -> Candidatos base sin pre-hashear: {len(candidatos_raw)}")

# E. Expansión shabef (SHA-before): sha256 hex, sha256 raw, doble sha256
candidatos_eval = set()

for raw_b in candidatos_raw:
    # 1. Crudo directo
    candidatos_eval.add(raw_b)
    
    # 2. sha256(x).hexdigest() [REGLA CANÓNICA DE FASE 2 Y FASE 3.2]
    h1 = hashlib.sha256(raw_b).hexdigest().encode("ascii")
    candidatos_eval.add(h1)
    
    # 3. sha256(x).digest() (32 bytes crudos)
    d1 = hashlib.sha256(raw_b).digest()
    candidatos_eval.add(d1)
    
    # 4. sha256(sha256(x)).hexdigest() (Doble shabef)
    h2 = hashlib.sha256(d1).hexdigest().encode("ascii")
    candidatos_eval.add(h2)

candidatos_finales = sorted(list(candidatos_eval))
print(f"[+] Total de candidatos únicos para barrido AES: {len(candidatos_finales)}")

# ---------------------------------------------------------------------------
# 4. CARGA DE CANDADOS TARGET
# ---------------------------------------------------------------------------
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)
targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

# ---------------------------------------------------------------------------
# 5. BARRIDO CRIPTOGRÁFICO OPENSSL EVP (sha256 + md5)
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
# 6. BARRIDO CRIPTOGRÁFICO PBKDF2 (10,000 iteraciones)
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
# 7. BALANCE FINAL
# ---------------------------------------------------------------------------
total_operaciones = total_evp + total_pbkdf2
print("\n" + "=" * 80)
print(f"BALANCE FINAL EXPERIMENTO 758:")
print(f"  - Controles Positivos: 2/2 PASS 100% OK")
print(f"  - Candidatos Únicos Evaluados: {len(candidatos_finales)}")
print(f"  - Evaluaciones OpenSSL EVP: {total_evp}")
print(f"  - Evaluaciones PBKDF2: {total_pbkdf2}")
print(f"  - Total Evaluaciones AES: {total_operaciones}")
print(f"  - Hits Reales Encontrados: {len(hits_evp) + len(hits_pbkdf2)}")
print("=" * 80)
