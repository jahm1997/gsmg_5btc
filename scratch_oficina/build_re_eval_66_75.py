# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 66 al 75
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools
from pathlib import Path
from PIL import Image

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))
from gsmg_oracle import evaluar_candidato_aes, cargar_4_candados

# 1. Controles Positivos Obligatorios
candados = cargar_4_candados(str(BASE_DIR))
candados_activos = {
    "ct_p32_trailing": candados["ct_p32_trailing.txt"],
    "ct_salphaseion": candados["ct_salphaseion.txt"],
    "ct_cosmic": candados["ct_cosmic.txt"]
}

ct_p2 = base64.b64decode((BASE_DIR / "ct_phase2.txt").read_text().strip())
hp2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
c1 = evaluar_candidato_aes(ct_p2, hp2, md="sha256")
assert c1 and c1["racha"] >= 600, "Control P2 falló"

ct_p32 = base64.b64decode((BASE_DIR / "ct_phase32.txt").read_text().strip())
hp32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii")
c2 = evaluar_candidato_aes(ct_p32, hp32, md="sha256")
assert c2 and c2["racha"] >= 400, "Control P3.2 falló"
print("[+] Controles positivos Fase 2 y Fase 3.2: 100% PASS.")

respuestas_dir = BASE_DIR / "respuestas_re_evaluacion"
respuestas_dir.mkdir(exist_ok=True)

def ejecutar_evaluacion(exp_id, script_name, raw_cands):
    # Asegurar candidatos únicos normalizados
    cands_set = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_set.add(c)
        elif isinstance(c, str) and c.strip():
            cands_set.add(c.strip())
    
    # Sort determinista
    cands_list = sorted(list(cands_set), key=lambda x: (1, x) if isinstance(x, bytes) else (0, str(x).encode("utf-8", errors="ignore")))
    
    total_evals = 0
    hits_secp = []
    hits_racha = []
    paddings = []
    
    for cand in cands_list:
        if isinstance(cand, bytes):
            b_cand = cand
            cand_repr = cand.hex()[:40]
            variants = [
                ("raw_bytes", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
        else:
            b_cand = cand.encode("utf-8", errors="ignore")
            cand_repr = cand[:40]
            variants = [
                ("crudo", b_cand),
                ("sha256_hex", hashlib.sha256(b_cand).hexdigest().encode("ascii")),
                ("sha256_raw", hashlib.sha256(b_cand).digest())
            ]
        
        for vname, pwb in variants:
            for cname, ct in candados_activos.items():
                for md in ["sha256", "md5"]:
                    total_evals += 1
                    res = evaluar_candidato_aes(ct, pwb, md=md)
                    if res:
                        tipo = res.get("tipo")
                        racha = res.get("racha", 0)
                        pkcs7 = res.get("pkcs7_valido", False)
                        if tipo == "SECP256K1_HIT":
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "detalle": res
                            }
                            hits_secp.append(hit_info)
                            print("🔥 [¡¡¡HIT SECP256K1 ENCONTRADO!!!]:", hit_info)
                        elif racha >= 20:
                            hit_info = {
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "racha": racha,
                                "texto": res.get("texto_parcial", "")[:80]
                            }
                            hits_racha.append(hit_info)
                            print("✨ [HIT TEXTO RACHA >= 20]:", hit_info)
                        elif pkcs7:
                            paddings.append({
                                "candado": cname, "candidato": cand_repr,
                                "variante": vname, "md": md, "pad_len": res.get("pad_len", 0)
                            })
                            
    out_file = respuestas_dir / f"exp_{exp_id:03d}_results.json"
    data = {
        "exp_id": exp_id,
        "script_original": script_name,
        "total_candidatos": len(cands_list),
        "total_evaluaciones": total_evals,
        "hits_secp256k1": hits_secp,
        "hits_texto_racha": hits_racha,
        "padding_validos": paddings,
        "anomalias": []
    }
    out_file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[+] Exp {exp_id:03d} ({script_name}): {len(cands_list)} cands -> {total_evals} evals -> {len(hits_secp)} SECP hits. Guardado.")
    return data

# =========================================================================
# EXPERIMENTO 66: canciones_orwell_filenames
# =========================================================================
def obtener_candidatos_exp66():
    phrases = set()
    wr_lyrics = [
        "white rabbit", "whiterabbit", "White Rabbit",
        "one pill makes you larger", "one pill makes you small",
        "onepillmakesyoularger", "onepillmakesyousmall",
        "and the ones that mother gives you don't do anything at all",
        "the ones that mother gives you dont do anything at all",
        "go ask alice when she's ten feet tall", "go ask alice when shes ten feet tall",
        "go ask alice", "goaskalice", "when she's ten feet tall", "whenshestenfeettall",
        "when logic and proportion have fallen sloppy dead",
        "and the white knight is talking backwards", "the white knight is talking backwards",
        "and the red queen's off with her head", "red queen off with her head",
        "remember what the dormouse said", "rememberwhatthedormousesaid",
        "dormouse", "the dormouse",
        "feed your head", "feedyourhead", "Feed your head", "Feed Your Head",
        "feed your head feed your head", "feedyourheadfeedyourhead",
        "when the men on the chessboard get up and tell you where to go",
        "when the men on the chessboard", "men on the chessboard",
        "surrealistic pillow", "surrealisticpillow",
        "grace slick", "graceslick"
    ]
    phrases.update(wr_lyrics)

    lucy_lyrics = [
        "lucy in the sky with diamonds", "lucyintheskywithdiamonds",
        "Lucy in the Sky with Diamonds", "Lucy in the sky with diamonds",
        "lucy in the sky", "lucyinthesky",
        "picture yourself in a boat on a river", "pictureyourselfinaboatonariver",
        "with tangerine trees and marmalade skies", "tangerine trees and marmalade skies",
        "tangerine trees", "tangerinetrees", "marmalade skies", "marmaladeskies",
        "somebody calls you you answer quite slowly", "you answer quite slowly",
        "a girl with kaleidoscope eyes", "girl with kaleidoscope eyes", "kaleidoscope eyes",
        "kaleidoscopeeyes", "the girl with kaleidoscope eyes",
        "cellophane flowers of yellow and green", "cellophane flowers", "cellophaneflowers",
        "yellow and green", "yellowandgreen",
        "towering over your head", "toweringoveryourhead",
        "look for the girl with the sun in her eyes", "sun in her eyes",
        "and she's gone", "and shes gone",
        "follow her down to a bridge by a fountain", "bridge by a fountain",
        "newspaper taxis appear on the shore", "newspaper taxis", "newspapertaxis",
        "waiting to take you away",
        "climb in the back with your head in the clouds", "head in the clouds",
        "picture yourself on a train in a station", "train in a station",
        "with plasticine porters with looking glass ties", "plasticine porters",
        "looking glass ties", "looking glass", "lookingglass",
        "suddenly someone is there at the turnstile", "someone is there at the turnstile",
        "sgt peppers lonely hearts club band", "sgt pepper", "sgtpepper",
        "john lennon", "paul mccartney", "julian lennon", "lucy odonnell", "lucy vodden",
        "lsd", "LSD"
    ]
    phrases.update(lucy_lyrics)

    orwell_phrases = [
        "george orwell", "georgeorwell", "George Orwell",
        "eric arthur blair", "ericarthurblair",
        "1984", "nineteen eighty four", "nineteeneightyfour", "nineteen eighty-four",
        "big brother", "bigbrother", "big brother is watching you", "bigbrotheriswatchingyou",
        "room 101", "room101", "Room 101",
        "war is peace", "freedom is slavery", "ignorance is strength",
        "war is peace freedom is slavery ignorance is strength",
        "warispeacefreedomisslaveryignoranceisstrength",
        "2 + 2 = 5", "2+2=5", "two plus two equals five", "twoplustwoequalsfive",
        "winston and julia", "winstonandjulia", "winston smith", "winstonsmith", "julia",
        "animal farm", "animalfarm",
        "all animals are equal but some animals are more equal than others",
        "four legs good two legs bad", "four legs good two legs better"
    ]
    phrases.update(orwell_phrases)

    filenames = [
        "README.md", "README", "readme.md", "readme",
        "puzzle.png", "puzzle", "PUZZLE.PNG",
        "phase0", "Phase0", "phase 0", "Phase 0",
        "phase1", "phase 1", "phase2", "phase 2",
        "phase3", "phase 3", "phase3.1", "phase 3.1", "phase3.2", "phase 3.2",
        "phase4", "phase 4", "phase5", "phase 5",
        "theseedisplanted", "the seed is planted",
        "theflowerblossoms", "the flower blossoms",
        "causality", "Causality",
        "jacquefresco", "jacque fresco",
        "giveitjustonesecond", "give it just one second",
        "heisenbergsuncertaintyprinciple", "heisenberg's uncertainty principle",
        "yellowblueprimes", "yellow blue primes",
        "matrixsumlist", "matrix sum list",
        "lastwordsbeforearchichoice", "last words before archi choice",
        "thematrixhasyou", "the matrix has you",
        "white_rabbit.txt", "whiterabbit.txt", "white rabbit.txt"
    ]
    phrases.update(filenames)

    # Upper case versions
    all_cands = set(phrases)
    for p in list(phrases):
        all_cands.add(p.upper())
        all_cands.add(p.title())
    return all_cands

# =========================================================================
# EXPERIMENTO 67: compuertas_binarias_11x11
# =========================================================================
def obtener_candidatos_exp67():
    def is_prime(n):
        if n < 2: return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0: return False
        return True

    dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
    total_str = dbbi + faed
    prime_chars = [total_str[p - 1] for p in range(1, 662) if is_prime(p)]
    
    filters = {
        "par_1_impar_0": lambda c: 1 if (ord(c) - 96) % 2 == 0 else 0,
        "impar_1_par_0": lambda c: 1 if (ord(c) - 96) % 2 != 0 else 0,
        "vocal_1_cons_0": lambda c: 1 if c in "aei" else 0,
        "cons_1_vocal_0": lambda c: 1 if c not in "aei" else 0,
        "primo_1_comp_0": lambda c: 1 if c in "bceg" else 0,
        "comp_1_primo_0": lambda c: 1 if c not in "bceg" else 0,
        "alto_1_bajo_0": lambda c: 1 if ord(c) - 96 > 5 else 0,
        "bajo_1_alto_0": lambda c: 1 if ord(c) - 96 <= 5 else 0,
        "solo_g": lambda c: 1 if c == 'g' else 0,
        "solo_b": lambda c: 1 if c == 'b' else 0,
        "solo_d": lambda c: 1 if c == 'd' else 0,
        "solo_f": lambda c: 1 if c == 'f' else 0,
    }
    
    cands = set()
    for fname, ffunc in filters.items():
        bits = [ffunc(c) for c in prime_chars]
        bstr = "".join(str(b) for b in bits)
        cands.add(bstr)
        bytes_15 = bytes(int(bstr[i:i+8], 2) for i in range(0, 120, 8))
        cands.add(bytes_15)
        cands.add(bytes_15.hex())
        # Reversed bits
        rbstr = bstr[::-1]
        cands.add(rbstr)
        rbytes_15 = bytes(int(rbstr[i:i+8], 2) for i in range(0, 120, 8))
        cands.add(rbytes_15)
        cands.add(rbytes_15.hex())
    return cands

# =========================================================================
# EXPERIMENTO 68: bella_mascotas_amigos
# =========================================================================
def obtener_candidatos_exp68():
    candidate_names = [
        "bella", "Bella", "BELLA",
        "ciao bella", "ciaobella", "Ciao Bella", "CiaoBella", "ciao bella o", "ciaobellao",
        "bella o", "bellao",
        "winston", "Winston", "WINSTON",
        "alice", "Alice", "ALICE",
        "neo", "Neo", "NEO",
        "peter", "Peter", "peter rabbit", "peterrabbit",
        "roger", "roger rabbit", "rogerrabbit",
        "bugs", "bugs bunny", "bugsbunny",
        "snowball", "Snowball",
        "thumper", "Thumper",
        "luna", "Luna",
        "daisy", "Daisy",
        "fluffy", "Fluffy",
        "oreo", "Oreo",
        "doublethink", "Doublethink", "DOUBLETHINK",
        "doblepensar", "Doblepensar",
        "eric blair", "ericblair", "Eric Blair", "eric_blair",
        "george orwell", "georgeorwell",
        "room 101", "room101", "Room 101",
        "ministry of love", "ministryoflove",
        "ministry of truth", "ministryoftruth",
        "golden country", "goldencountry",
        "winston and julia", "winstonandjulia", "winston & julia",
        "julia and winston", "juliaandwinston",
        "winston julia", "julia winston",
        "feed your head", "feedyourhead",
        "white rabbit", "whiterabbit"
    ]
    cands = set(candidate_names)
    for c in candidate_names:
        cands.add(c.upper())
        cands.add(c.title())
    return cands

# =========================================================================
# EXPERIMENTO 69: espirales_11x11_matriz
# =========================================================================
def obtener_candidatos_exp69():
    def is_prime(n):
        if n < 2: return False
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0: return False
        return True

    dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
    total_str = dbbi + faed
    prime_chars = [total_str[p - 1] for p in range(1, 662) if is_prime(p)]
    grid = [prime_chars[i*11:(i+1)*11] for i in range(11)]

    def spiral_ccw_topleft(N):
        coords = []
        top, bottom, left, right = 0, N - 1, 0, N - 1
        while top <= bottom and left <= right:
            for r in range(top, bottom + 1): coords.append((r, left))
            left += 1
            for c in range(left, right + 1): coords.append((bottom, c))
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, right))
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((top, c))
                top += 1
        return coords

    def spiral_cw_topleft(N):
        coords = []
        top, bottom, left, right = 0, N - 1, 0, N - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1): coords.append((top, c))
            top += 1
            for r in range(top, bottom + 1): coords.append((r, right))
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((bottom, c))
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, left))
                left += 1
        return coords

    def spiral_from_center(N, ccw=True):
        coords = [(N//2, N//2)]
        r, c = N//2, N//2
        step = 1
        dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)] if ccw else [(0, 1), (1, 0), (0, -1), (-1, 0)]
        d_idx = 0
        while len(coords) < N * N:
            for _ in range(2):
                dr, dc = dirs[d_idx]
                for _ in range(step):
                    r += dr; c += dc
                    if 0 <= r < N and 0 <= c < N: coords.append((r, c))
                d_idx = (d_idx + 1) % 4
            step += 1
        return coords[:N*N]

    traversals = {
        "spiral_ccw_phase0": spiral_ccw_topleft(11),
        "spiral_cw": spiral_cw_topleft(11),
        "spiral_center_ccw": spiral_from_center(11, ccw=True),
        "spiral_center_cw": spiral_from_center(11, ccw=False),
        "spiral_ccw_phase0_rev": list(reversed(spiral_ccw_topleft(11))),
        "spiral_cw_rev": list(reversed(spiral_cw_topleft(11)))
    }

    filters = {
        "par_1_impar_0": lambda c: 1 if (ord(c) - 96) % 2 == 0 else 0,
        "impar_1_par_0": lambda c: 1 if (ord(c) - 96) % 2 != 0 else 0,
        "vocal_1_cons_0": lambda c: 1 if c in "aei" else 0,
        "cons_1_vocal_0": lambda c: 1 if c not in "aei" else 0,
        "primo_1_comp_0": lambda c: 1 if c in "bceg" else 0,
        "comp_1_primo_0": lambda c: 1 if c not in "bceg" else 0,
        "alto_1_bajo_0": lambda c: 1 if ord(c) - 96 > 5 else 0,
        "bajo_1_alto_0": lambda c: 1 if ord(c) - 96 <= 5 else 0,
    }

    cands = set()
    for tname, path in traversals.items():
        # Letras en orden de espiral
        chars_path = [grid[r][c] for r, c in path]
        cands.add("".join(chars_path))
        for fname, ffunc in filters.items():
            bits = [ffunc(c) for c in chars_path]
            bstr = "".join(str(b) for b in bits)
            cands.add(bstr)
            bytes_15 = bytes(int(bstr[i:i+8], 2) for i in range(0, 120, 8))
            cands.add(bytes_15)
            cands.add(bytes_15.hex())
    return cands

# =========================================================================
# EXPERIMENTO 70: yellowblueprimes_exacto
# =========================================================================
def obtener_candidatos_exp70():
    yb_forms = [
        "BBBYBBBYBBY", "bbbybbbybby",
        "YYYBYYYBYYB", "yyybyyybyyb",
        "11101110110", "00010001001",
        "776", "0x776", "0x0776", "89", "0x89", "0x089",
        "72331477179103127151167191",
        "7,23,31,47,71,79,103,127,151,167,191",
        "7 23 31 47 71 79 103 127 151 167 191",
        "47127191",
        "723317179103151167",
        "72331717910315116747127191",
        "47127191723317179103151167",
    ]
    ml = ["6108766549978798108108736759668", "610876654997879", "8108108736759668"]
    lw = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
    yy = ["yinyang", "lucy", "Lucy", "betterhalf", "better half", "purplepill", "purple", "17ucy1"]
    
    cands = set(yb_forms)
    for yb_val, ml_val, lw_val, yy_val in itertools.product(yb_forms, ml, lw, yy):
        cands.add(yb_val + ml_val + lw_val + yy_val)
        cands.add(yb_val + lw_val + ml_val + yy_val)
        cands.add(f"{yb_val} {ml_val} {lw_val} {yy_val}")
    return cands

# =========================================================================
# EXPERIMENTO 71: lucy_apellidos_faed_hex
# =========================================================================
def obtener_candidatos_exp71():
    surnames = [
        "Bogaert", "bogaert", "Bogaart", "bogaart", "Bogart", "bogart", "Bogaerts", "bogaerts",
        "Boomgaert", "boomgaert", "Boomgaard", "boomgaard", "Borger", "borger",
        "de Haas", "de haas", "deHaas", "dehaas", "Haas", "haas", "Haasnoot", "haasnoot",
        "Konijn", "konijn", "Konijnenburg", "konijnenburg", "Konings", "konings",
        "Vermeer", "vermeer", "de Jong", "dejong"
    ]
    first_names = ["Lucy", "lucy", "Lucie", "lucie", "Lucia", "lucia", "Loes", "loes", "Luus", "luus"]
    cands = set()
    for fn in first_names:
        for sn in surnames:
            cands.add(f"{fn} {sn}")
            cands.add(f"{fn}{sn}")
            cands.add(f"{fn}_{sn}")
            cands.add(f"{fn}-{sn}")
            cands.add(f"{fn.lower()}{sn.lower()}")
            cands.add(f"{fn.lower()} {sn.lower()}")
            
    hex_words = [
        "faed", "FAED", "0xfaed", "0xFAED", "64237",
        "fefefe", "FEFEFE", "#fefefe", "#FEFEFE", "0xfefefe", "0xFEFEFE",
        "fefefe faed", "faed fefefe", "faed_fefefe", "fefefe_faed",
        "faed lucy", "lucy faed", "faed_lucy", "lucy_faed",
        "fefefe lucy", "lucy fefefe", "fefefe_lucy", "lucy_fefefe",
        "difcidb", "difc", "difcidb lucy", "lucy difcidb"
    ]
    cands.update(hex_words)
    
    dates = [
        "20042019", "20-04-2019", "20190420", "2019-04-20", "200419", "20-04-19",
        "11052020", "11-05-2020", "20200511", "2020-05-11", "110520", "11-05-20",
        "03012009", "03-01-2009", "20090103", "2009-01-03"
    ]
    for d in dates:
        cands.add(d)
        for fn in ["lucy", "Lucy"]:
            cands.add(f"{fn}{d}")
            cands.add(f"{fn} {d}")
            cands.add(f"{fn}_{d}")
            cands.add(f"{d}{fn}")
            cands.add(f"{d} {fn}")
    return cands

# =========================================================================
# EXPERIMENTO 72: duck_rabbit_ilusion
# =========================================================================
def obtener_candidatos_exp72():
    duck_rabbit_words = [
        "duck", "Duck", "DUCK",
        "duck rabbit", "duck-rabbit", "duckrabbit", "Duck Rabbit", "Duck-Rabbit",
        "rabbit duck", "rabbit-duck", "rabbitduck", "Rabbit Duck", "Rabbit-Duck",
        "duck or rabbit", "duck or a rabbit", "rabbit or duck", "rabbit or a duck",
        "duck and rabbit", "rabbit and duck",
        "jastrow", "Jastrow", "joseph jastrow", "josephjastrow",
        "wittgenstein", "Wittgenstein", "ludwig wittgenstein", "ludwigwittgenstein",
        "philosophical investigations", "philosophicalinvestigations",
        "eend", "Eend", "EEND",
        "konijn eend", "konijn-eend", "konijneend",
        "eend konijn", "eend-konijn", "eendkonijn",
        "eend of konijn", "konijn of eend",
        "witte eend", "witteeend",
        "kaninchen und ente", "kaninchenundente",
        "ente und kaninchen", "enteundkaninchen",
        "welche thiere gleichen einander am meisten",
        "pato", "Pato", "pato conejo", "pato o conejo",
        "pollo", "gallo", "chicken", "rooster", "hen", "bird",
        "gestalt", "Gestalt", "aspect perception", "seeing as", "seeing-as",
        "optical illusion", "opticalillusion", "ambiguous figure", "ambiguousfigure",
        "duck lucy", "lucy duck", "eend lucy", "lucy eend",
        "cosmic duck", "cosmicduck", "the duck", "theduck"
    ]
    cands = set(duck_rabbit_words)
    for w in duck_rabbit_words:
        cands.add(w.upper())
        cands.add(w.title())
    return cands

# =========================================================================
# EXPERIMENTO 73: rotacion_matriz_pato
# =========================================================================
def obtener_candidatos_exp73():
    img = Image.open(BASE_DIR / "puzzle.png").convert("RGB")
    cell_w = 1047 / 14
    cell_h = 1047 / 14

    matrix = []
    for r in range(14):
        row = []
        for c in range(14):
            cx = int((c + 0.5) * cell_w)
            cy = int((r + 0.5) * cell_h)
            col = img.getpixel((cx, cy))
            if (col[0] < 50 and col[1] < 50 and col[2] < 50) or (col[0] < 100 and col[1] < 100 and col[2] > 150):
                bit = 1
            else:
                bit = 0
            row.append(bit)
        matrix.append(row)

    def rot90_cw(m): return [list(reversed(col)) for col in zip(*m)]
    def rot180(m): return [list(reversed(row)) for row in reversed(m)]
    def rot270_cw(m): return [list(col) for col in reversed(list(zip(*m)))]

    def spiral_ccw(N=14):
        coords = []
        top, bottom, left, right = 0, N - 1, 0, N - 1
        while top <= bottom and left <= right:
            for r in range(top, bottom + 1): coords.append((r, left))
            left += 1
            for c in range(left, right + 1): coords.append((bottom, c))
            bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, right))
                right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((top, c))
                top += 1
        return coords

    def spiral_cw(N=14):
        coords = []
        top, bottom, left, right = 0, N - 1, 0, N - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1): coords.append((top, c))
            top += 1
            for r in range(top, bottom + 1): coords.append((r, right))
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1): coords.append((bottom, c))
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1): coords.append((r, left))
                left += 1
        return coords

    rotations = {
        "original_0deg": matrix,
        "rot_90deg_cw": rot90_cw(matrix),
        "rot_180deg": rot180(matrix),
        "rot_270deg_cw": rot270_cw(matrix),
    }

    paths = {
        "spiral_ccw": spiral_ccw(14),
        "spiral_cw": spiral_cw(14),
    }

    cands = set()
    for rname, rmat in rotations.items():
        for pname, path in paths.items():
            bits = [rmat[r][c] for r, c in path]
            bstr = "".join(str(b) for b in bits)
            cands.add(bstr)
            for off in range(8):
                chunk = bstr[off:off+192]
                if len(chunk) == 192:
                    b_bytes = bytes(int(chunk[i:i+8], 2) for i in range(0, 192, 8))
                    cands.add(b_bytes)
                    cands.add(b_bytes.hex())
    return cands

# =========================================================================
# EXPERIMENTO 74: tres_incognitas_salph_inner
# =========================================================================
def obtener_candidatos_exp74():
    YBP = [
        "yellowblueprimes",
        "BBBYBBBYBBY", "bbbybbbybby",
        "11101110110", "00010001001",
        "0x776", "776", "1910", "137",
        "72331477179103127151167191",
        "71791511671917233147103127",
        "51923711131723", "23711131723519",
        "915", "159", "2357",
    ]
    MSL = [
        "matrixsumlist",
        "6108766549978798108108736759668",
        "8108108736759668610876654997879",
        "610876654997879", "8108108736759668",
        "5876564378776778597535657667",
        "7467768954666564646797774775",
    ]
    LW = [
        "lastwordsbeforearchichoice",
        "theone", "ciaobella", "ciaobellao",
        "ireallyhopeyouretheoneciaobellao",
        "reinsertingtheprimebasics", "returntothesourcecodes",
    ]
    SOUP_TOKENS = [
        "", "thispassword", "enter", "thispasswordenter", "enterthispassword",
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "anstoo", "shabefanstoo", "theseedisplanted"
    ]
    cands = set()
    for y in YBP:
        for m in MSL:
            for l in LW:
                for s in SOUP_TOKENS:
                    if s:
                        cands.add(f"{y}{m}{l}{s}")
                        cands.add(f"{s}{y}{m}{l}")
                    else:
                        cands.add(f"{y}{m}{l}")
    return cands

# =========================================================================
# EXPERIMENTO 75: 4_vectores_loshu_salphaseion
# =========================================================================
def obtener_candidatos_exp75():
    PHASE_ANSWERS = [
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "causality",
        "causalitySafenetLunaHSM111100x736B6E61622065687420726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R52b4E/8/8/8/8",
        "1a57c572caf3272255d2b9b23d73c933b9a43d53912b9470933834a627f8f822",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f7233a691e6b58f560224739a6f924f5011a5f72e71ce4c",
        "THEMATRIXHASYOU", "thematrixhasyou",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    ]
    
    salph_tokens = ["salph", "phase", "ion", "alpha", "zion", "salphaseion", "SALPHASEION"]
    orwell_tokens = [
        "war is peace", "freedom is slavery", "ignorance is strength",
        "warispeace", "freedomisslavery", "ignoranceisstrength",
        "doublethink", "blackwhite", "crimethink"
    ]
    loshu_tokens = [
        "492357816", "492", "357", "816",
        "loshu", "LoShu", "magic square", "magicsquare"
    ]
    
    cands = set(PHASE_ANSWERS)
    cands.update(salph_tokens)
    cands.update(orwell_tokens)
    cands.update(loshu_tokens)
    
    # Pares combinados
    for p1 in PHASE_ANSWERS[:5]:
        for p2 in PHASE_ANSWERS[:5]:
            cands.add(p1 + p2)
            cands.add(p1 + ":" + p2)
            
    # XOR hashes
    def xor_bytes(b1: bytes, b2: bytes) -> bytes:
        return bytes(x ^ y for x, y in zip(b1, b2))
        
    for p1 in PHASE_ANSWERS[:4]:
        for p2 in PHASE_ANSWERS[:4]:
            h1 = hashlib.sha256(p1.encode()).digest()
            h2 = hashlib.sha256(p2.encode()).digest()
            cands.add(xor_bytes(h1, h2))
            cands.add(xor_bytes(h1, h2).hex())
            
    return cands

# =========================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1
# =========================================================================
if __name__ == '__main__':
    print("\n=======================================================")
    print(" INICIANDO BATCH EXP 66 AL 75 (1 POR 1)")
    print("=======================================================\n")
    
    experimentos = [
        (66, "experimento_66_canciones_orwell_filenames.py", obtener_candidatos_exp66),
        (67, "experimento_67_compuertas_binarias_11x11.py", obtener_candidatos_exp67),
        (68, "experimento_68_bella_mascotas_amigos.py", obtener_candidatos_exp68),
        (69, "experimento_69_espirales_11x11_matriz.py", obtener_candidatos_exp69),
        (70, "experimento_70_yellowblueprimes_exacto.py", obtener_candidatos_exp70),
        (71, "experimento_71_lucy_apellidos_faed_hex.py", obtener_candidatos_exp71),
        (72, "experimento_72_duck_rabbit_ilusion.py", obtener_candidatos_exp72),
        (73, "experimento_73_rotacion_matriz_pato.py", obtener_candidatos_exp73),
        (74, "experimento_74_tres_incognitas_salph_inner.py", obtener_candidatos_exp74),
        (75, "experimento_75_4_vectores_loshu_salphaseion.py", obtener_candidatos_exp75),
    ]
    
    for exp_id, sname, fn_gen in experimentos:
        print(f"\n---> Procesando Exp {exp_id:03d}...")
        cands = fn_gen()
        print(f"     Candidatos generados: {len(cands)}")
        ejecutar_evaluacion(exp_id, sname, cands)
        
    print("\n=======================================================")
    print(" BATCH EXP 66 AL 75 FINALIZADO EXITOSAMENTE")
    print("=======================================================\n")
