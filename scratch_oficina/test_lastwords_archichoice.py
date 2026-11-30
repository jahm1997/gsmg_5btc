# -*- coding: utf-8 -*-
import sys, os, hashlib, base64
from pathlib import Path

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

candados = cargar_4_candados(str(BASE_DIR))

# Controles positivos
ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

phrases = [
    # 1. Del monólogo propio del puzzle
    "ciaobellao",
    "ciao bella o",
    "ciaobella",
    "ciao bella",
    "ciao",
    "bellao",
    "bella o",
    "ireallyhopeyouretheoneciaobellao",
    "i really hope youre the one ciao bella o",
    "i really hope you're the one ciao bella o",
    "youretheoneciaobellao",
    "you're the one ciao bella o",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "good luck nevertheless i really hope youre the one ciao bella o",
    "good luck nevertheless i really hope you're the one ciao bella o",
    "goodlucknevertheless",
    "ireallyhopeyouretheone",
    "i really hope youre the one",
    "i really hope you're the one",
    "youretheone",
    "you're the one",
    "youre the one",
    
    # 2. De la escena de la película The Matrix Reloaded (Architect choice)
    "she is going to die and there is nothing that you can do to stop it",
    "sheisgoingtodieandthereisnothingthatyoucandotostopit",
    "she is going to die",
    "sheisgoingtodie",
    "there is nothing that you can do to stop it",
    "thereisnothingthatyoucandotostopit",
    "hope is the quintessential human delusion",
    "hopeisthequintessentialhumandelusion",
    "hope is the quintessential human delusion simultaneously the source of your greatest strength and your greatest weakness",
    "hopeisthequintessentialhumandelusionsimultaneouslythesourceofyourgreateststrengthandyourgreatestweakness",
    "the problem is choice",
    "theproblemischoice",
    "if i were you i would hope that we do not meet again",
    "ifiwereyouiwouldhopethatwedonotmeetagain",
    "we wont",
    "we won't",
    "wewont",
    "choice",
    "the choice",
    "two doors",
    "twodoors",
    "the door to your right",
    "thedoortoyourright",
    "the door to your left",
    "thedoortoyourleft",
    "the door on your right",
    "thedooronyourright",
    "the door on your left",
    "thedooronyourleft",
    "the right door",
    "therightdoor",
    "the left door",
    "theleftdoor",
    
    # 3. Concatenaciones literales
    "lastwordsbeforearchichoice",
    "last words before archi choice",
    "thispassword",
    "this password",
    "lastwordsbeforearchichoicethispassword",
    "lastwordsbeforearchichoice thispassword",
    "last words before archi choice this password",
    "thispasswordlastwordsbeforearchichoice",
]

# Variaciones: lowercase, uppercase, sha256_hex, raw
total_evals = 0
hits = []

for phrase in phrases:
    cand_variants = [
        phrase.encode("utf-8"),
        phrase.lower().encode("utf-8"),
        phrase.upper().encode("utf-8"),
        phrase.replace(" ", "").encode("utf-8"),
        phrase.replace("'", "").encode("utf-8"),
    ]
    # Deduplicar
    seen = set()
    unique_cands = []
    for c in cand_variants:
        if c not in seen:
            seen.add(c)
            unique_cands.append(c)
            # sha256 hex de la frase
            h_hex = hashlib.sha256(c).hexdigest().encode("ascii")
            if h_hex not in seen:
                seen.add(h_hex)
                unique_cands.append(h_hex)
                
    for cand in unique_cands:
        for cname, ct in candados.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand, md=md)
                if res and (res.get("racha", 0) >= 20 or res.get("tipo") == "SECP256K1_HIT" or res.get("pkcs7_valido", False)):
                    hits.append((cname, cand, md, res))

print(f"Total evaluaciones ejecutadas: {total_evals}")
print(f"Hits encontrados: {len(hits)}")
if hits:
    for h in hits:
        print("  HIT:", h)
else:
    print("[*] Resultado: 0 hits en las frases de lastwordsbeforearchichoice.")
