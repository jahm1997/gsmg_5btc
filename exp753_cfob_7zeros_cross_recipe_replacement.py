#!/usr/bin/env python3
"""
Exp 753: The 7 Zeros of CFOB, Cross-Recipe Replacements, and SalPhaseIon Inner Oracle.

Hypothesis inspired by the User:
1. cfob (29 chars) has exactly 7 zeros (o=0) at indices:
   Z = [2, 9, 13, 14, 19, 23, 24]
2. These 7 positions are the exact "zero out" mask ("along the way, some characters need to be zeroed out")
   applied to the recipes and assets:
   - ourfirsthintisyourlastcommand (29 chars)
   - reinsertingtheprimebasics (25 chars)
   - reinserting the prime basics (28 chars)
   - return to the source codes (26 chars)
   - lastwordsbeforearchichoice (26 chars)
   - dbbi (91 chars)
3. The Vigenère subtraction string: lordcnkmdilpbsyflkhappbomgrjv (hint - cfob) starting with "lord".
4. Sándwich assembly around salph_inner (80B):
   shabef(modified_command) + enter + shabef(anstoo)

Protocol Strict-Compliance:
- Controls: ct_phase2.txt -> 648B, ct_phase32.txt -> 2422B (PASS 2/2).
- Targets: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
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
print("EXPERIMENTO 753: LOS 7 CEROS DE CFOB Y REEMPLAZO ZERO-OUT CRUZADO EN RECETAS")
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

pw_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = gsmg_oracle.evaluar_candidato_aes(candados_control["p2"], pw_p2, "sha256")
assert res_p2 is not None and len(res_p2["pt"]) == 648, f"Control P2 falló: {res_p2}"
print(f"  [*] Control P2 PASS: {len(res_p2['pt'])} bytes recuperados.")

pw_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = gsmg_oracle.evaluar_candidato_aes(candados_control["p32"], pw_p32, "sha256")
assert res_p32 is not None and len(res_p32["pt"]) == 2422, f"Control P32 falló: {res_p32}"
print(f"  [*] Control P32 PASS: {len(res_p32['pt'])} bytes recuperados.")
print("  [*] CONTROLES POSITIVOS: 2/2 PASS.")

# ---------------------------------------------------------------------------
# 2. CARGA DE CANDADOS AUTÉNTICOS
# ---------------------------------------------------------------------------
print("\n[+] 2. Cargando Candados Auténticos...")
candados = gsmg_oracle.cargar_4_candados(BASE_DIR)

# ---------------------------------------------------------------------------
# 3. GENERACIÓN DE CANDIDATOS: LOS 7 CEROS Y REEMPLAZOS CRUZADOS
# ---------------------------------------------------------------------------
print("\n[+] 3. Generando Candidatos basados en los 7 Ceros y Recetas Cruzadas...")

Z = [2, 9, 13, 14, 19, 23, 24] # Índices de 'o' (0) en cfob

assets = {
    'hint': 'ourfirsthintisyourlastcommand',
    'hint_upper': 'OURFIRSTHINTISYOURLASTCOMMAND',
    'arch_conn': 'reinsertingtheprimebasics',
    'arch_conn_upper': 'REINSERTINGTHEPRIMEBASICS',
    'arch_spaced': 'reinserting the prime basics',
    'arch_spaced_upper': 'REINSERTING THE PRIME BASICS',
    'source_conn': 'returntothesourcecodes',
    'source_spaced': 'return to the source codes',
    'lastwords_conn': 'lastwordsbeforearchichoice',
    'dbbi': 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe',
    'times_conn': 'TheTimes03Jan2009Chancelloronbrinkofsecondbailoutforbanks',
    'times_spaced': 'The Times 03/Jan/2009 Chancellor on brink of second bailout for banks',
}

cands_raw = set()

# A. Aplicación de la Máscara Z a cada Asset
for name, text in assets.items():
    valid_z = [idx for idx in Z if idx < len(text)]
    if not valid_z:
        continue
    
    # 1. Caracteres extraídos en las posiciones cero
    extracted = "".join(text[i] for i in valid_z)
    cands_raw.add(extracted)
    cands_raw.add(extracted[::-1])
    
    # 2. Caracteres reemplazados por '0'
    zeroed_0 = "".join('0' if i in valid_z else text[i] for i in range(len(text)))
    cands_raw.add(zeroed_0)
    
    # 3. Caracteres reemplazados por byte nulo '\x00'
    zeroed_null = "".join('\x00' if i in valid_z else text[i] for i in range(len(text)))
    cands_raw.add(zeroed_null)
    
    # 4. Caracteres en posiciones cero eliminados
    deleted = "".join(text[i] for i in range(len(text)) if i not in valid_z)
    cands_raw.add(deleted)
    cands_raw.add(deleted[::-1])
    
    # 5. Caracteres reemplazados por ' ' (espacio)
    spaced = "".join(' ' if i in valid_z else text[i] for i in range(len(text)))
    cands_raw.add(spaced)

# B. Cruce de 29 Caracteres (Vigenère/Caesar con cfob)
vigenere_strings = [
    "lordcnkmdilpbsyflkhappbomgrjv",         # hint - cfob digits (comienza con 'lord')
    "lordcnkmdilpbsyflkhappbomgrjv"[::-1],
    "rarhovaalipxpsyxdypavxdomsjrl",         # hint + cfob digits
    "rarhovaalipxpsyxdypavxdomsjrl"[::-1],
    "pmjxynqoxsplzicvpqtallzmoujrf",         # Beaufort
    "pmjxynqoxsplzicvpqtallzmoujrf"[::-1],
    "olxwxmpnwgokywquopsokkyactiqe",         # cfob - hint
    "qzfgnuzzkwowogmwcxoouwccariqk",         # cfob + hint
    # Sub-bloques significativos
    "lord",
    "lordcnkmdil",
    "happbomgrjv",
    "happ",
    "bom"
]
for vs in vigenere_strings:
    cands_raw.add(vs)
    cands_raw.add(vs.upper())

# C. Los Números Decimales Crudos de cfob y agda
cfob_decimal = "36026487402470099740341006948"
agda_decimal = "174161018595377387932283725836301293648834223172419022725145445"
cands_raw.add(cfob_decimal)
cands_raw.add(agda_decimal)
cands_raw.add(f"{cfob_decimal}{agda_decimal}")
cands_raw.add(f"{agda_decimal}{cfob_decimal}")

# D. Ensamblaje del Sándwich de SalPhaseIon con las variantes derivadas
# Fórmula del sándwich: shabef(CMD) + enter + shabef(ANSTOO)
# donde CMD es una de las derivaciones de los 7 ceros
candidatos_passwords = set()

for s in cands_raw:
    # Contraseña directa
    candidatos_passwords.add(s)
    
    # SHA-256 hex digest
    try:
        s_bytes = s.encode("latin1")
        h = hashlib.sha256(s_bytes).hexdigest()
        candidatos_passwords.add(h)
    except:
        pass

# Sándwich estricto: shabef(CMD) + [enter] + shabef(ANSTOO)
top_cmds = [
    "ou0firsth0nti00ourl0stc00mand",
    "oufirsthntiourlstcmand",
    "risyaom",
    "lordcnkmdilpbsyflkhappbomgrjv",
    "lord",
    "re0nserti0gth00rime0asi00",
    "rensertigthrimeasi",
    "inepbcs",
    "reinserting the prime basics",
    "reinsertingtheprimebasics",
    "lastwordsbeforearchichoice",
    "thispassword"
]

ans_variants = ["anstoo", "ans too", "yinyang", "salvation", "enter", ""]

for cmd in top_cmds:
    shabef_cmd = hashlib.sha256(cmd.encode("latin1")).hexdigest()
    for ans in ans_variants:
        if ans:
            shabef_ans = hashlib.sha256(ans.encode("latin1")).hexdigest()
        else:
            shabef_ans = ""
            
        for delim in ["", "\n", " ", ":", "\x00"]:
            if shabef_ans:
                candidatos_passwords.add(f"{shabef_cmd}{delim}{shabef_ans}")
                candidatos_passwords.add(f"thispassword{delim}{shabef_cmd}{delim}{shabef_ans}")
                candidatos_passwords.add(f"{shabef_cmd}{delim}enter{delim}{shabef_ans}")
            else:
                candidatos_passwords.add(f"{shabef_cmd}")
                candidatos_passwords.add(f"thispassword{delim}{shabef_cmd}")

candidatos_list = list(candidatos_passwords)
print(f"  [*] Total de candidatos únicos a evaluar: {len(candidatos_list)}")

# ---------------------------------------------------------------------------
# 4. BARRIDO CRIPTOGRÁFICO CONTRA salph_inner, p32_trailing Y cosmic
# ---------------------------------------------------------------------------
print("\n[+] 4. Ejecutando Barrido Criptográfico Integral (EVP sha256 + md5)...")

targets = [
    ("ct_salphaseion.txt", candados["ct_salphaseion.txt"]),
    ("ct_p32_trailing.txt", candados["ct_p32_trailing.txt"]),
    ("ct_cosmic.txt", candados["ct_cosmic.txt"]),
]

hits = []
total_evals = 0

for c_name, ct_bytes in targets:
    print(f"  -> Evaluando {c_name}...")
    for pw in candidatos_list:
        pw_b = pw.encode("latin1", errors="ignore")
        for kdf in ["sha256", "md5"]:
            total_evals += 1
            res = gsmg_oracle.evaluar_candidato_aes(ct_bytes, pw_b, kdf)
            if res is not None:
                hits.append({
                    "candado": c_name,
                    "password": pw[:60],
                    "kdf": kdf,
                    "res": res
                })
                print(f"\n[HIT] Candado: {c_name} | Password: {pw[:50]} | KDF: {kdf} | Tipo: {res['tipo']}")
                print(f"  Preview: {res['pt'][:64]}")

# 5. Check PBKDF2 (10,000 iter) on top candidates
print("\n[+] 5. Verificando PBKDF2-HMAC-SHA256 (10,000 iter) sobre candidatos de alto potencial...")
pbkdf2_evals = 0
for c_name, ct_bytes in targets:
    salt = ct_bytes[8:16]
    ciphertext = ct_bytes[16:]
    for pw in top_cmds + ["lord", "risyaom", cfob_decimal, "lordcnkmdilpbsyflkhappbomgrjv"]:
        pw_b = pw.encode("latin1", errors="ignore")
        derived = hashlib.pbkdf2_hmac("sha256", pw_b, salt, 10000, 48)
        key = derived[:32]
        iv = derived[32:48]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        pbkdf2_evals += 1
        pad_len = pt[-1]
        if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
            unpadded = pt[:-pad_len]
            racha = gsmg_oracle.racha_imprimible(unpadded)
            if racha >= 16:
                hits.append({"candado": c_name, "password": pw, "kdf": "pbkdf2", "res": {"tipo": "PBKDF2", "pt": unpadded}})
                print(f"\n[PBKDF2 HIT] {c_name} | {pw} | Racha: {racha} | Preview: {unpadded[:64]}")

print(f"\n[+] Total de evaluaciones criptográficas ejecutadas: {total_evals + pbkdf2_evals} ({total_evals} EVP + {pbkdf2_evals} PBKDF2)")
print(f"[+] Total de coincidencias encontradas: {len(hits)}")

if len(hits) == 0:
    print("\n[+] Conclusión Exp 753: 0 hits directos. Las sustituciones de los 7 ceros de cfob y las cadenas Vigenère 'lord' no abren directamente salph_inner, p32_trailing o cosmic bajo EVP/PBKDF2.")
