"""
test_exp444_cosmic_duality_toc_essay_names.py
Experimento 444 (Propuesta D - La estructura interior de Cosmic Duality):
Evaluación de la estructura real y verificada del libro "Cosmic Duality" (Time-Life, 1991):
- Essay inicial: "The Unity of Opposites"
- Chapter 1: "Dualities As Old As Time"
- Chapter 2: "The Battle of the Sexes"
- Chapter 3: "In the Grasp of Ageless Evil"
- Chapter 4: "The Triumph of Good"

Cruces con los 4 ingredientes de la Receta Cósmica (ct_cosmic.txt):
1. yellowblueprimes = 479484
2. matrixsumlist = 6108766549978798108108736759668
3. lastwordsbeforearchichoice = ciaobellao
4. yinyang = candidatos derivados del ensayo "The Unity of Opposites" y nombres de capítulos:
   - "The Unity of Opposites"
   - "theunityofopposites"
   - "Dualities As Old As Time"
   - "dualitiesasoldastime"
   - "Taijitu"
   - "Zoroastrianism"
   - "The Triumph of Good"
   - etc.

Evaluación también contra salph_inner y p32_trailing con gsmg_oracle.py
(racha ASCII/EBCDIC >= 24 y secp256k1 contra las direcciones de Bitcoin).
"""

import os
import sys
import base64
import hashlib

sys.path.append(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
import gsmg_oracle

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(os.path.join(BASE_DIR, "ct_cosmic.txt"), "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

with open(os.path.join(BASE_DIR, "ct_salphaseion.txt"), "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(os.path.join(BASE_DIR, "ct_p32_trailing.txt"), "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

# Componentes de la Receta Cósmica
YBP = "479484"
MSL = "6108766549978798108108736759668"
LWB = "ciaobellao"

CANDIDATOS_YINYANG_LIBRO = [
    # El ensayo introductorio sobre Yin-Yang
    "The Unity of Opposites",
    "theunityofopposites",
    "THE UNITY OF OPPOSITES",
    "Unity of Opposites",
    "unityofopposites",
    
    # Capítulos
    "Dualities As Old As Time",
    "dualitiesasoldastime",
    "The Battle of the Sexes",
    "thebattleofthesexes",
    "In the Grasp of Ageless Evil",
    "inthegraspofagelessevil",
    "The Triumph of Good",
    "thetriumphofgood",
    
    # Conceptos clave del ensayo
    "Taijitu",
    "taijitu",
    "TAIJITU",
    "Mysteries of the Unknown",
    "mysteriesoftheunknown",
    "Time-Life Books",
    "Time-Life",
    "timelife",
    "Zoroaster",
    "Zoroastrianism",
    "Ahura Mazda",
    "Angra Mainyu",
    "Ahriman"
]

print(f"Candidatos derivados del interior de Cosmic Duality: {len(CANDIDATOS_YINYANG_LIBRO)}")

hits = 0
total_pruebas = 0

for yy in CANDIDATOS_YINYANG_LIBRO:
    # 1. Ensamble de la Receta Cósmica: YBP + MSL + LWB + YY
    receta_directa = f"{YBP}{MSL}{LWB}{yy}"
    receta_espacios = f"{YBP} {MSL} {LWB} {yy}"
    
    # Variantes de passphrase para ct_cosmic
    cands_cosmic = [
        receta_directa,
        receta_espacios,
        yy # El candidato suelto por si abre salph_inner o p32_trailing
    ]
    
    for c_str in cands_cosmic:
        b_c = c_str.encode('utf-8')
        pases = [
            hashlib.sha256(b_c).hexdigest().encode('ascii'),
            b_c,
            hashlib.sha256(hashlib.sha256(b_c).hexdigest().encode('ascii')).hexdigest().encode('ascii'),
            hashlib.sha256(b_c).digest()
        ]
        
        for p in pases:
            # Evaluar en ct_cosmic si es receta
            if c_str != yy:
                total_pruebas += 1
                res_c = gsmg_oracle.evaluar_candidato_aes(ct_cosmic, p)
                if res_c:
                    print(f"[!] HIT EN ct_cosmic! YY: {yy}, Res: {res_c}")
                    hits += 1
            else:
                # Evaluar en salph_inner y p32_trailing si es el término suelto
                for ct_name, ct_bytes in [("salph_inner", ct_salph), ("ct_p32_trailing", ct_p32)]:
                    total_pruebas += 1
                    res_s = gsmg_oracle.evaluar_candidato_aes(ct_bytes, p)
                    if res_s:
                        print(f"[!] HIT EN {ct_name}! Término: {yy}, Res: {res_s}")
                        hits += 1

print(f"\nExp 444 completado.")
print(f"Total pruebas evaluadas: {total_pruebas}, Hits: {hits}")

