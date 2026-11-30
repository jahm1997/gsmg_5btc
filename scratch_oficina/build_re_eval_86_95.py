# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 86 al 95
GSMG 5 BTC Challenge - Cumplimiento Estricto (/strict-compliance)

Protocolo:
- Oráculo dual: OpenSSL EVP KDF sha256 y md5.
- Candados activos: ct_p32_trailing.txt, ct_salphaseion.txt, ct_cosmic.txt.
- Verificación elíptica SECP256K1 sobre HALF (1GSMG1...) y LUCY (17ucy1...).
- Detección de rachas de texto continuo >= 20 (sin filtros destructivos de ratio).
- Control positivo previo validado 100%.
- Cada experimento se guarda individualmente en respuestas_re_evaluacion/exp_XXX_results.json.
"""

import sys, os, hashlib, base64, re, json, itertools, hmac
from pathlib import Path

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
    cands_set = set()
    for c in raw_cands:
        if isinstance(c, bytes):
            cands_set.add(c)
        elif isinstance(c, str) and c.strip():
            cands_set.add(c.strip())
            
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
# EXPERIMENTO 86: mecanismo1_typos_discurso
# =========================================================================
def obtener_candidatos_exp86():
    typo_chars = ['u', 'i', 'c', 'h', 'o']
    cands = set()
    for r in range(2, 6):
        for p in itertools.permutations(typo_chars, r):
            cands.add("".join(p))
            cands.add("".join(p).upper())
    typo_words = [
        "waisting", "prices", "throphies", "fourty", "ciaobellao",
        "waistingpricesthrophies", "waisting prices throphies",
        "waisting prices and throphies", "fourtywaistingpricesthrophies",
        "fourty waisting prices throphies", "fourty waisting prices and throphies",
        "waistingpricesthrophieslikethis", "worthlesspricesandthrophieslikethis",
        "worthlesspricesandthrophies", "hundredfourty", "hundred fourty",
        "worthhundredfourty", "worthhundredfourtyoftheinvestment",
        "worth hundred fourty of the investment",
    ]
    for tw in typo_words:
        cands.add(tw)
        cands.add(tw.upper())
        cands.add(tw.title())
    return cands

# =========================================================================
# EXPERIMENTO 87: mecanismo2_zion_gsmg_familia
# =========================================================================
def obtener_candidatos_exp87():
    zion_pairs = [
        "alphaandomega", "alphaomega", "alpha and omega",
        "alphasion", "alphazion", "alpha and zion", "alpha and seion",
        "thesourceandzion", "sourceandzion", "source zion", "thesourcezion",
        "fromthesourcetozion", "fromalphatozion",
        "zion", "seion", "sion", "Zion", "Seion", "Sion",
        "salphaseion", "salphaseseion", "salphasezion",
        "salvationzion", "salvationseion",
        "theoneandzion", "neoandtrinity", "neoandzion",
        "marketmaker", "automatedmarketmaker", "amm",
        "arbitragebot", "cryptocurrencytrading", "autotrading",
        "gsmg", "gsmg.io", "gsmgio", "gsmg exchange", "gsmgplatform",
        "highfrequencytrading", "orderbook", "orderbooktrading",
        "gridtrading", "gridbot",
        "friendsandfamily", "friends and family", "familyandfriends",
        "friendsandfamilyworkingtogether", "workingtogether",
        "myfriendsandfamily", "friendsandfamilycantogettoallmydata",
    ]
    cands = set(zion_pairs)
    for zp in zion_pairs:
        cands.add(zp.lower())
        cands.add(zp.upper())
    return cands

# =========================================================================
# EXPERIMENTO 88: mecanismo3_xor_hmac_inversiones
# =========================================================================
def obtener_candidatos_exp88():
    YBP_LIST = ["BBBYBBBYBBY", "0x776", "yellowblueprimes"]
    MSL_LIST = ["6108766549978798108108736759668", "matrixsumlist"]
    LW_LIST = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
    YY_LIST = [
        "yinyang", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe", "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
        "lucy", "betterhalf", "42", "101010", "whiterabbit", "duckrabbit",
        "vicyouwon", "globallysupportingmygeneration", "puzzlepiece",
    ]
    def xor2(b1, b2):
        return bytes(x ^ y for x, y in zip(b1, b2))

    cands = set()
    for y, m, l, yy in itertools.product(YBP_LIST, MSL_LIST, LW_LIST, YY_LIST):
        hy = hashlib.sha256(y.encode()).digest()
        hm = hashlib.sha256(m.encode()).digest()
        hl = hashlib.sha256(l.encode()).digest()
        hyy = hashlib.sha256(yy.encode()).digest()
        h_xor4 = xor2(xor2(hy, hm), xor2(hl, hyy))
        cands.add(h_xor4)
        cands.add(h_xor4.hex())

        h_left = hashlib.sha256((y + m).encode()).digest()
        h_right = hashlib.sha256((l + yy).encode()).digest()
        h_xor2 = xor2(h_left, h_right)
        cands.add(h_xor2)
        cands.add(h_xor2.hex())

        msg1 = (y + m + l).encode()
        k1 = yy.encode()
        hmac1 = hmac.new(k1, msg1, hashlib.sha256).digest()
        cands.add(hmac1)
        cands.add(hmac1.hex())
    return cands

# =========================================================================
# EXPERIMENTO 89: mecanismo4_matriz_primos_bacon_baudot
# =========================================================================
def obtener_candidatos_exp89():
    MAT_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"
    MAT_110 = MAT_121[11:]

    BACON_DICT = {format(i, "05b"): chr(ord('a') + i) for i in range(26)}
    gates = {
        "odd_1": lambda c: "1" if (ord(c) - ord('a') + 1) % 2 == 1 else "0",
        "even_1": lambda c: "0" if (ord(c) - ord('a') + 1) % 2 == 1 else "1",
        "vowel_1": lambda c: "1" if c in "aei" else "0",
        "cons_1": lambda c: "0" if c in "aei" else "1",
        "prime_1": lambda c: "1" if c in "bceg" else "0",
        "comp_1": lambda c: "0" if c in "bceg" else "1",
        "gt5_1": lambda c: "1" if c in "fghi" else "0",
        "lt5_1": lambda c: "0" if c in "fghi" else "1",
    }

    cands = set()
    for seq in [MAT_110, MAT_121[:120], MAT_121[1:]]:
        for g_name, g_fn in gates.items():
            bits = "".join(g_fn(c) for c in seq)
            letters = [BACON_DICT.get(bits[i:i+5], "?") for i in range(0, len(bits)-4, 5)]
            s = "".join(letters)
            if "?" not in s:
                cands.add(s)
                cands.add(s.upper())
    return cands

# =========================================================================
# EXPERIMENTO 90: paso1_retorno_de_la_pieza
# =========================================================================
def obtener_candidatos_exp90():
    piezas_base = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality", "freewill", "thematrixhasyou", "jacquefresco",
        "heisenbergsuncertaintyprinciple", "giveitjustonesecond",
        "causalitySafenetLunaHSM111100x736B000000000000B5KR",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "half", "betterhalf", "halfandbetterhalf", "puzzlepiece", "hashthetext",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "89727c59cf54743e49e3ccb543883a45a31a9807a1639d48b789ef6722bc30a9",
        "vicyouwon", "youwon", "vic", "thispassword", "enter",
    ]
    cands = set(piezas_base)
    for p in piezas_base:
        cands.add(p.upper())
        cands.add(p.lower())
    return cands

# =========================================================================
# EXPERIMENTO 91: paso2_yellowblueprimes_numeros
# =========================================================================
def obtener_candidatos_exp91():
    ybp_candidates = [
        "2476", "7624", "24 76", "76 24", "24-76", "76-24",
        "4060", "6040", "100", "915", "159", "9 15", "15 9", "9-15", "15-9",
        "51923711131723", "23711131723519", "519", "23711131723", "17232357111319",
        "yellow9blue15", "yellow24blue76", "yellow519blue23711131723",
        "BBBYBBBYBBY", "bbbybbbybby", "0x776", "776",
    ]
    cands = set(ybp_candidates)
    for y in ybp_candidates:
        cands.add(y.upper())
        cands.add(y.lower())
    return cands

# =========================================================================
# EXPERIMENTO 92: paso3_p32_matrix_doors
# =========================================================================
def obtener_candidatos_exp92():
    candidates = [
        "twodoors", "two doors", "thedoortoyourright", "thedoortoyourleft",
        "doortotheright", "doortotheleft", "leftdoor", "rightdoor",
        "right", "left", "thesource", "source", "zion", "trinity",
        "salvationofzion", "salvation of zion", "thesalvationofzion",
        "the end of your species", "theendofyourspecies", "wewont", "we wont",
        "if i were you i would hope we never meet again",
        "ifiwereyouiwouldhopewenevermeetagain",
        "whyamihere", "why am i here", "wakeupyou", "wake up you",
        "wakeupneo", "wake up neo", "whyneo", "why neo",
        "whyamiherewakeupyouneo", "why am i here? wake up, you neo",
    ]
    cands = set(candidates)
    for c in candidates:
        cands.add(c.lower())
        cands.add(c.upper())
    return cands

# =========================================================================
# EXPERIMENTO 93: paso4_first_hint_command
# =========================================================================
def obtener_candidatos_exp93():
    commands_and_hints = [
        "gobacktothefirstpuzzlepiecewithoutfurtherado",
        "go back to the first puzzle piece without further ado",
        "gobacktothefirstpuzzlepiece", "go back to the first puzzle piece",
        "hushhush", "hush hush", "hush",
        "bewarethattherabbitsnestmaycontainawholelotmore",
        "beware that the rabbits nest may contain a whole lot more",
        "therabbitsnestmaycontainawholelotmore",
        "rabbitsnest", "rabbits nest", "rabbit nest", "rabbit",
        "rosesarewhitebutoftenred", "roses are white but often red",
        "yellowhasanumberandsodoesblue", "yellow has a number and so does blue",
        "hashthetext", "hash the text", "post/phase1verification", "phase1verification",
        "firstorzero", "first or zero", "0or1", "zeroorone",
        "rab", "1812", "rab1812", "1812bit", "r=18a=1b=2", "18,1,2",
    ]
    cands = set(commands_and_hints)
    for ch in commands_and_hints:
        cands.add(ch.lower())
        cands.add(ch.upper())
    return cands

# =========================================================================
# EXPERIMENTO 94: paso5_rab_tail_digits_abba1
# =========================================================================
def obtener_candidatos_exp94():
    rab_candidates = [
        "RABNARVODNHUBYAXVAKDNXUORACNBOA",
        "rabnarvodnhubyaxvakdnxuoracnboa",
        "RCUHGQGCUNMWBFPAFJLOBUAUDHRAEBTJFNVVBV",
        "rcuhgqgcunmwbfpafjlobuauadhraebtjfnvvbv",
        "WDSURCAURBNACROURQGDBUONCHIUFBHAIBFAXVCDYUUXSMTROU",
        "wdsurcaurbnacrourqgdbuonchiufbhaibfaxvcdyuuxsmtrou",
        "Z..RBAFDBNABRCFD.GD.CNBHABURBEAABKAXWBVAFFQUHRLRCF",
        "W.BFRCAFDBNACROFD.GDBFONCHIURBEAIBRAXVCVAFFQUBXTRO",
        "CRCCUYMGPOFWDGCCUROUNUOPCFSAPBFFPAFCACFJUFLCOBUCAU",
        "BRCBUGXGUFCRZDGBCFDCUNFCMBFVAUFBRFPARBOBFJFRLBOBUB"
    ]
    cands = set(rab_candidates)
    for rc in rab_candidates:
        cands.add(rc.lower())
        cands.add(rc.upper())
    return cands

# =========================================================================
# EXPERIMENTO 95: paso6_rab_cosmic_recipe
# =========================================================================
def obtener_candidatos_exp95():
    rab_candidates = [
        "RABNARVODNHUBYAXVAKDNXUORACNBOA",
        "RCUHGQGCUNMWBFPAFJLOBUAUDHRAEBTJFNVVBV",
        "WDSURCAURBNACROURQGDBUONCHIUFBHAIBFAXVCDYUUXSMTROU",
        "Z..RBAFDBNABRCFD.GD.CNBHABURBEAABKAXWBVAFFQUHRLRCF",
        "W.BFRCAFDBNACROFD.GDBFONCHIURBEAIBRAXVCVAFFQUBXTRO",
    ]
    ybp = ["BBBYBBBYBBY", "0x776", "776", "915"]
    msl = ["6108766549978798108108736759668"]
    lw = ["ciaobella", "theone", "ciaobellao"]
    
    cands = set()
    for y in ybp:
        for m in msl:
            for l in lw:
                for r in rab_candidates:
                    cands.add(f"{y}{m}{l}{r}")
                    cands.add(f"{y} {m} {l} {r}")
    return cands

# =========================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1
# =========================================================================
if __name__ == '__main__':
    print("\n=======================================================")
    print(" INICIANDO BATCH EXP 86 AL 95 (1 POR 1)")
    print("=======================================================\n")
    
    experimentos = [
        (86, "experimento_86_mecanismo1_typos_discurso.py", obtener_candidatos_exp86),
        (87, "experimento_87_mecanismo2_zion_gsmg_familia.py", obtener_candidatos_exp87),
        (88, "experimento_88_mecanismo3_xor_hmac_inversiones.py", obtener_candidatos_exp88),
        (89, "experimento_89_mecanismo4_matriz_primos_bacon_baudot.py", obtener_candidatos_exp89),
        (90, "experimento_90_paso1_retorno_de_la_pieza.py", obtener_candidatos_exp90),
        (91, "experimento_91_paso2_yellowblueprimes_numeros.py", obtener_candidatos_exp91),
        (92, "experimento_92_paso3_p32_matrix_doors.py", obtener_candidatos_exp92),
        (93, "experimento_93_paso4_first_hint_command.py", obtener_candidatos_exp93),
        (94, "experimento_94_paso5_rab_tail_digits_abba1.py", obtener_candidatos_exp94),
        (95, "experimento_95_paso6_rab_cosmic_recipe.py", obtener_candidatos_exp95),
    ]
    
    for exp_id, sname, fn_gen in experimentos:
        print(f"\n---> Procesando Exp {exp_id:03d}...")
        cands = fn_gen()
        print(f"     Candidatos generados: {len(cands)}")
        ejecutar_evaluacion(exp_id, sname, cands)
        
    print("\n=======================================================")
    print(" BATCH EXP 86 AL 95 FINALIZADO EXITOSAMENTE")
    print("=======================================================\n")
