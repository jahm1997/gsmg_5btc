import os, sys, base64, hashlib
from pathlib import Path

sys.path.insert(0, ".")
import gsmg_oracle

# Load the 3 targets:
# 1. p32_trailing (80B)
p32_raw = Path('ct_p32_trailing.txt').read_bytes()
p32_ct = base64.b64decode(b"".join(p32_raw.split()))

# 2. salph_inner (80B)
salph_raw = Path('ct_salphaseion.txt').read_bytes()
salph_ct = base64.b64decode(b"".join(salph_raw.split()))

# 3. cosmic (1328B)
cosmic_raw = Path('ct_cosmic.txt').read_bytes()
cosmic_ct = base64.b64decode(b"".join(cosmic_raw.split()))

# The strings containing WINS and SHOCK
str_p0 = "TSHOCTIIOTNXNAQISTMZIZAZATECTIOAENAIOQAREZEBWINSTSIEETTIINEAVOTU"
str_p1 = "INEAVOTUEZEBWINSTSHOCTIIATECTIOASTMZIZAZTSIEETTIENAIOQAROTNXNAQI"
str_p2 = "STMZIZAZTSHOCTIIATECTIOAINEAVOTUOTNXNAQITSIEETTIENAIOQAREZEBWINS"
str_p3 = "INEAVOTUATECTIOATSIEETTIOTNXNAQIENAIOQARTSHOCTIIEZEBWINSSTMZIZAZ"

cands = [
    str_p0, str_p0.lower(),
    str_p1, str_p1.lower(),
    str_p2, str_p2.lower(),
    str_p3, str_p3.lower(),
    "oneforonefourforone",
    "one for one four for one",
    "one for one, four for one",
    "1141",
    "cp1141",
    "1 for 1, 4 for 1",
    "1 for 1 4 for 1",
    "1for14for1",
    "WINS", "wins", "SHOCK", "shock",
    "youwonwins", "youwon wins",
    "youwon desk jrk", "youwondeskjrk",
    "zebwins", "ezebwins",
    "shoct", "tshoct",
]

print(f"Testing {len(cands)} core candidates on p32_trailing, salph_inner, and cosmic...")

hits = []
for c in cands:
    b_cand = c.encode('utf-8')
    h_cand = hashlib.sha256(b_cand).hexdigest().encode('ascii')
    
    for pw in [b_cand, h_cand]:
        for md in ['sha256', 'md5']:
            # 1. p32_trailing
            r_p32 = gsmg_oracle.evaluar_candidato_aes(p32_ct, pw, md=md)
            if r_p32 and (r_p32.get('racha', 0) >= 16 or r_p32.get('tipo') == 'SECP256K1_HIT'):
                print(f"!!! HIT EN P32_TRAILING !!! cand='{c}' md={md} -> {r_p32}")
                hits.append(('p32_trailing', c, md, r_p32))
            
            # 2. salph_inner
            r_salph = gsmg_oracle.evaluar_candidato_aes(salph_ct, pw, md=md)
            if r_salph and (r_salph.get('racha', 0) >= 16 or r_salph.get('tipo') == 'SECP256K1_HIT'):
                print(f"!!! HIT EN SALPH_INNER !!! cand='{c}' md={md} -> {r_salph}")
                hits.append(('salph_inner', c, md, r_salph))
            
            # 3. cosmic
            r_cosmic = gsmg_oracle.evaluar_candidato_aes(cosmic_ct, pw, md=md)
            if r_cosmic and (r_cosmic.get('racha', 0) >= 16 or r_cosmic.get('tipo') == 'SECP256K1_HIT'):
                print(f"!!! HIT EN COSMIC !!! cand='{c}' md={md} -> {r_cosmic}")
                hits.append(('cosmic', c, md, r_cosmic))

print(f"Evaluation complete. Total hits: {len(hits)}")
