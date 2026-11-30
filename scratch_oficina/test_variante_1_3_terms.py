# -*- coding: utf-8 -*-
"""
Variante 1.3 — Términos Técnicos de Ajedrez y Teoría de Juegos
Evalúa conceptos técnicos, paradojas y reglas de ajedrez/teoría de juegos para:
"Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
"""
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

terms = [
    # 1. Paradojas y finales de ajedrez (Stalemate, Zugzwang, Desperado, Underpromotion)
    "stalemate",
    "zugzwang",
    "desperado",
    "underpromotion",
    "perpetual check",
    "perpetualcheck",
    "triangulation",
    "zwischenzug",
    "in between move",
    "inbetweenmove",
    "insufficient material",
    "insufficientmaterial",
    "dead position",
    "deadposition",
    "threefold repetition",
    "threefoldrepetition",
    "fifty move rule",
    "fiftymoverule",
    "armageddon",
    "sudden death",
    "suddendeath",
    
    # 2. Aperturas y aperturas de tristeza ("Son of sorrow" -> sad board)
    "benoni",
    "benoni defense",
    "benonidefense",
    "son of sorrow",
    "sonofsorrow",
    
    # 3. Términos en holandés (idioma materno de Jrk)
    "patstelling",
    "zetdwang",
    "eeuwig schaak",
    "eeuwigschaak",
    "onderpromotie",
    "remise",
    "droevig bord",
    "droevigbord",
    "dood spoor",
    "doodspoor",
    
    # 4. Sacrificios y gambitos ("Raising the stakes")
    "sacrifice",
    "queen sacrifice",
    "queensacrifice",
    "king sacrifice",
    "kingsacrifice",
    "gambit",
    "queens gambit",
    "queensgambit",
    "kings gambit",
    "kingsgambit",
    
    # 5. Conceptos combinados con 14 y piezas
    "stalemate 14",
    "stalemate14",
    "zugzwang 14",
    "zugzwang14",
    "desperado 14",
    "desperado14",
    "underpromotion 14",
    "underpromotion14",
    "armageddon 14",
    "armageddon14",
    "benoni 14",
    "benoni14",
    "sad board stalemate",
    "sadboardstalemate",
    "sad board zugzwang",
    "sadboardzugzwang",
    "sad board 14",
    "sadboard14",
    "sad board",
    "sadboard",
    
    # 6. Frases literales normalizadas bajo /(aaa, connected enf)
    "raisingthestakeswithoutextrachancesofwinning",
    "raising the stakes without extra chances of winning",
    "raising the stakes",
    "raisingthestakes",
    "without extra chances of winning",
    "withoutextrachancesofwinning",
    "no extra chances of winning",
    "noextrachancesofwinning",
    "extra chances of winning",
    "extrachancesofwinning",
]

candidatos_terms = set()
for t in terms:
    candidatos_terms.add(t)
    candidatos_terms.add(t.lower())
    candidatos_terms.add(t.upper())
    candidatos_terms.add(t.title())
    candidatos_terms.add(t.replace(" ", ""))

print(f"[+] Total candidatos Términos Técnicos: {len(candidatos_terms)}")

total_evals = 0
hits = []

for cand_str in sorted(candidatos_terms):
    variants = [
        cand_str.encode("utf-8"),
        hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("ascii"),
        hashlib.sha256(cand_str.encode("utf-8")).digest(),
    ]
    for cand_bytes in variants:
        for cname, ct in candados.items():
            for md in ["sha256", "md5"]:
                total_evals += 1
                res = evaluar_candidato_aes(ct, cand_bytes, md=md)
                if res and (res.get("racha", 0) >= 20 or res.get("tipo") == "SECP256K1_HIT" or res.get("pkcs7_valido", False)):
                    hits.append((cname, cand_str, md, res))

print(f"Total evaluaciones ejecutadas: {total_evals}")
print(f"Hits encontrados: {len(hits)}")
if hits:
    for h in hits:
        print("  [HIT DETECTADO]:", h)
else:
    print("[*] Variante 1.3 evaluada al 100%: 0 hits en términos técnicos de ajedrez.")
