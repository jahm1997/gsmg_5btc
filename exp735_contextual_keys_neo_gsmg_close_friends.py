"""
EXPERIMENTO 735: Verificación de Claves Contextuales del Autor Jrk Bgrt (@SoWut)
- Las pistas explícitas de Julio 2026: "My close friends have the best chance of solving it" (#66573).
- La fecha del pasaporte de Neo en The Matrix: 11 SEP 01 (expiración) y 12 SEP 91 (emisión) (#8048, #8516).
- El significado canónico de GSMG: "Globally supporting my generation" (#9047).
- La conexión con el libro Cosmic Duality (Time-Life, 1991) y la dualidad 1991 <-> 91.
- Controles Positivos Obligatorios: Fase 2 y Fase 3.2.
"""

import os
import sys
import hashlib
import base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, check_secp256k1_privkey, cargar_4_candados

# 1. Controles positivos obligatorios
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
h_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
res_p2 = evaluar_candidato_aes(ct_p2, h_p2, md="sha256")
assert res_p2 and res_p2.get("accepted"), f"Control Fase 2 FAILED: {res_p2}"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
h_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
res_p32 = evaluar_candidato_aes(ct_p32, h_p32, md="sha256")
assert res_p32 and res_p32.get("accepted"), f"Control Fase 3.2 FAILED: {res_p32}"

print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

# 2. Cargar candados
candados = cargar_4_candados(str(BASE_DIR))
print(f"[+] Candados cargados: {list(candados.keys())}")

# 3. Compilar lista de candidatos contextuales
candidatos_contextuales = [
    # A. Significado de GSMG (#9047)
    "globallysupportingmygeneration",
    "Globally supporting my generation",
    "Globally Supporting My Generation",
    "globally supporting my generation",
    "globally_supporting_my_generation",
    "globally-supporting-my-generation",
    "gsmg", "GSMG", "gsmg.io", "GSMG.IO",
    
    # B. Neo's Passport (#8048, #8516)
    "11sep2001", "11sep01", "11-09-2001", "11092001", "20010911", "010911",
    "11 september 2001", "11 September 2001", "september112001",
    "12sep1991", "12sep91", "12-09-1991", "12091991", "19910912", "910912",
    "12 september 1991", "12 September 1991", "september121991",
    "11sep0112sep91", "12sep9111sep01",
    "thomasanderson", "Thomas A. Anderson", "thomasaanderson",
    "neo", "Neo", "theone", "The One",
    
    # C. Close Friends / Personas cercanas (#66573, #325, #1408)
    "closefriends", "close friends", "myclosefriends", "my close friends",
    "ewout", "Ewout", "ewoutm", "EwoutM",
    "betterhalf", "better half", "thebetterhalf", "the better half",
    "halfandbetterhalf", "half and better half",
    "jrk", "Jrk", "jrk bgrt", "jrk.agency", "sowut", "SoWut",
    
    # D. 1991 & Cosmic Duality
    "1991", "cosmicduality1991", "1991cosmicduality",
    "mysteriesoftheunknown", "Mysteries of the Unknown",
    "time-life", "Time-Life Books",
    
    # E. Variantes combinadas con terminal ('enter', 'thispassword', 'ans')
    "globallysupportingmygeneration enter",
    "enter globallysupportingmygeneration",
    "thispassword globallysupportingmygeneration",
    "globallysupportingmygeneration thispassword",
    "11sep01 enter", "12sep91 enter",
    "11092001 enter", "12091991 enter",
    "479484", "479 484", "479", "484",
    "yellow479blue484", "blue484yellow479",
]

# Expandir con hashes SHA-256 (hex y raw) y variantes en mayúsculas/minúsculas
candidatos_finales = []
for c in set(candidatos_contextuales):
    c_bytes = c.encode('utf-8')
    candidatos_finales.append((f"literal_{c[:20]}", c_bytes))
    # sha256 hex
    h_hex = hashlib.sha256(c_bytes).hexdigest().encode('ascii')
    candidatos_finales.append((f"sha256_hex_{c[:15]}", h_hex))
    # sha256 raw
    h_raw = hashlib.sha256(c_bytes).digest()
    candidatos_finales.append((f"sha256_raw_{c[:15]}", h_raw))

print(f"[+] Total candidatos contextuales únicos a evaluar: {len(candidatos_finales)}")

# 4. Evaluación sobre los candados
hits = []
total_evals = 0

for target_name, ct_bytes in candados.items():
    for desc, pw in candidatos_finales:
        for md in ["sha256", "md5"]:
            total_evals += 1
            res = evaluar_candidato_aes(ct_bytes, pw, md=md)
            if res and res.get("accepted"):
                hits.append((target_name, desc, md, res))
                print(f"🎉 HIT EN {target_name}! {desc} ({md}): {res}")

print(f"\n[+] Evaluaciones completadas: {total_evals}")
print(f"[+] Total de hits aceptados por el oráculo: {len(hits)}")
if not hits:
    print("[-] Cero hits con las claves contextuales directas.")
