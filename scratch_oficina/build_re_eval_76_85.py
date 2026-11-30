# -*- coding: utf-8 -*-
"""
Re-evaluación Saneada y Exhaustiva: Experimentos 76 al 85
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
# EXPERIMENTO 76: zeroed_out_todas_opciones
# =========================================================================
def obtener_candidatos_exp76():
    DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    FAED = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"
    FULL_661 = DBBI + FAED

    def is_prime(n):
        if n < 2: return False
        for k in range(2, int(n**0.5) + 1):
            if n % k == 0: return False
        return True

    PRIMES_UP_TO_661 = set(i for i in range(1, 662) if is_prime(i))

    cands = set()
    # 1. Zeroed out en primos vs compuestos
    zeroed_primes = "".join("0" if (i+1) in PRIMES_UP_TO_661 else ch for i, ch in enumerate(FULL_661))
    zeroed_composites = "".join(ch if (i+1) in PRIMES_UP_TO_661 else "0" for i, ch in enumerate(FULL_661))
    cands.add(zeroed_primes)
    cands.add(zeroed_composites)
    cands.add(zeroed_primes[:92])
    cands.add(zeroed_composites[:92])

    # 2. DEL (127) y 101010 / 42
    del_primes = "".join(chr(127) if (i+1) in PRIMES_UP_TO_661 else ch for i, ch in enumerate(FULL_661))
    cands.add(del_primes.encode("latin1", errors="ignore"))
    cands.add("101010")
    cands.add("42")
    cands.add("zeroedout")
    cands.add("zeroed_out")
    cands.add("arrayindexed")
    cands.add("array_indexed")
    return cands

# =========================================================================
# EXPERIMENTO 77: vic_youwon_door
# =========================================================================
def obtener_candidatos_exp77():
    DIFF_FWD = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
    PREFIX_21 = DIFF_FWD[:21]
    YOUWON = DIFF_FWD[21:27]
    TAIL_64 = DIFF_FWD[27:]
    
    cands = {
        DIFF_FWD, DIFF_FWD.upper(),
        PREFIX_21, PREFIX_21.upper(),
        YOUWON, YOUWON.upper(),
        TAIL_64, TAIL_64.upper(),
        "vicyouwon", "VICYOUWON", "vic_you_won",
        "vicyouwon" + TAIL_64,
        YOUWON + TAIL_64,
        PREFIX_21 + YOUWON,
    }
    
    # 8x8 grilla de tail_64
    grid_8x8 = [TAIL_64[i*8:(i+1)*8] for i in range(8)]
    # Columnas
    cols_str = "".join("".join(grid_8x8[r][c] for r in range(8)) for c in range(8))
    cands.add(cols_str)
    cands.add(cols_str.upper())
    return cands

# =========================================================================
# EXPERIMENTO 78: tablero_14_sad_board
# =========================================================================
def obtener_candidatos_exp78():
    VIC_28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    ROW1_14 = VIC_28[:14]
    ROW2_14 = VIC_28[14:]
    
    board_cands = [
        "Afubcdkingandoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
        "afubcdkingoraclequeenthingkymvpsonsadboardaswideasthefirstoneseen",
        "fubcdkingoraclequeenthingkymvps",
        "fubcdking", "oraclequeen", "thingkymvps", "sadboard",
        "sadboardbutaswideasthefirstoneseen",
        ROW1_14, ROW2_14,
        ROW1_14 + ROW2_14, ROW2_14 + ROW1_14,
        "".join(ROW1_14[c] + ROW2_14[c] for c in range(14)),
        "".join(ROW2_14[c] + ROW1_14[c] for c in range(14)),
        "42", "fortytwo", "theoryofeverything", "thetheoryofeverything",
        "101010", "104", "fefefe",
        "K12Q19", "K2Q9", "K3Q10", "K14Q14",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "halfandbetterhalf", "HALFBETTERHALF", "halfbetterhalf",
        "fundstolive", "FUNDSTOLIVE",
    ]
    cands = set(board_cands)
    for c in board_cands:
        cands.add(c.lower())
        cands.add(c.upper())
    return cands

# =========================================================================
# EXPERIMENTO 79: tail64_as_btc_key
# =========================================================================
def obtener_candidatos_exp79():
    TAIL_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
    DIFF_FWD = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
    DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
    M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    
    strings = [
        TAIL_64, DIFF_FWD, DBBI, M91,
        "vicyouwon" + TAIL_64,
        "youwon" + TAIL_64,
        TAIL_64.upper(), DIFF_FWD.upper(),
        "vic", "youwon", "vicyouwon"
    ]
    cands = set(strings)
    for s in strings:
        h1 = hashlib.sha256(s.encode("utf-8")).digest()
        cands.add(h1)
        cands.add(h1.hex())
        h2 = hashlib.sha256(h1).digest()
        cands.add(h2)
        cands.add(h2.hex())
    return cands

# =========================================================================
# EXPERIMENTO 80: vigenere_beaufort_tail64
# =========================================================================
def obtener_candidatos_exp80():
    TAIL_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
    KEYS = [
        "THEMATRIXHASYOU", "THEMATRIX", "MATRIX", "FUBCDORA", "FUBCD",
        "LUCY", "BETTERHALF", "HALF", "GSMG", "WHITERABBIT", "RABBIT",
        "CIAOBELLA", "CIAOBELLAO", "THEONE", "NEO", "TRINITY", "ALICE",
        "CAUSALITY", "ORWELL", "DOUBLETHINK", "ROOM101", "PURPLEPILL",
        "JACQUEFRESCO", "HEISENBERG", "FREEWILL", "SALPHASEION", "SALVATION",
        "VIC", "YOUWON", "ARCHITECT", "SOURCECODES", "PRIMEBASICS",
    ]
    def vigenere_dec(ct, key):
        res = []
        k_len = len(key)
        for i, c in enumerate(ct):
            shift = ord(key[i % k_len].lower()) - ord('a')
            p = (ord(c) - ord('a') - shift) % 26
            res.append(chr(p + ord('a')))
        return "".join(res)

    def beaufort_dec(ct, key):
        res = []
        k_len = len(key)
        for i, c in enumerate(ct):
            k_val = ord(key[i % k_len].lower()) - ord('a')
            c_val = ord(c) - ord('a')
            p = (k_val - c_val) % 26
            res.append(chr(p + ord('a')))
        return "".join(res)

    cands = set()
    for k in KEYS:
        cands.add(vigenere_dec(TAIL_64, k))
        cands.add(beaufort_dec(TAIL_64, k))
    for shift in range(1, 26):
        cands.add("".join(chr((ord(c) - ord('a') - shift) % 26 + ord('a')) for c in TAIL_64))
    return cands

# =========================================================================
# EXPERIMENTO 81: frente1_salph_inner_profundo
# =========================================================================
def obtener_candidatos_exp81():
    hint_commands = [
        "thispassword", "THISPASSWORD", "ThisPassword", "this password",
        "36026487402470099740341006948", "7468697370617373776f7264", "cfobfdhgdobdgooiigdocdaoofidh",
        "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
        "our first hint is your last command", "four first hint is your last command",
        "firsthintisyourlastcommand", "first hint is your last command",
        "ourfirsthint", "yourlastcommand", "firsthint", "lastcommand",
        "theseedisplanted", "the seed is planted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "HASHTHETEXT", "hashthetext", "hashthetextanstoo",
        "anstoo", "ANSTOO", "AnsToo", "aanstoot", "answertoo", "answer too"
    ]
    cands = set(hint_commands)
    # Combinaciones con enter
    for hc in ["thispassword", "ourfirsthintisyourlastcommand", "theseedisplanted"]:
        cands.add(f"{hc}enter")
        cands.add(f"enter{hc}")
        cands.add(f"{hc}\n")
        cands.add(f"{hc} anstoo")
    return cands

# =========================================================================
# EXPERIMENTO 82: frente2_p32_trailing_profundo
# =========================================================================
def obtener_candidatos_exp82():
    board_riddles = [
        "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
        "Raising the stakes without extra chances of winning",
        "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
        "A fubcd-king & oracle-queen",
        "thingky mvps",
        "on a sad board but as wide as the first one seen",
        "a sad board but as wide as the first one seen",
        "sad board but as wide as the first one seen",
        "sad board", "sadboard",
        "fubcd-king", "fubcdking",
        "oracle-queen", "oraclequeen",
        "fubcd", "oracle",
        "raisingthestakeswithoutextrachancesofwinning",
        "afubcdkingandoraclequeenthingkymvpsonsadboardbutaswideasthefirstoneseen",
        "afubcdkingoraclequeenthingkymvpsonsadboardaswideasthefirstoneseen",
        "B5KR/1r5B/2R52b4E/8/8/8/8",
        "Why am I here", "Wake up Neo", "The Matrix has you", "thematrixhasyou"
    ]
    cands = set(board_riddles)
    for br in board_riddles:
        cands.add(br.lower())
        cands.add(br.upper())
    return cands

# =========================================================================
# EXPERIMENTO 83: frente3_cosmic_humano
# =========================================================================
def obtener_candidatos_exp83():
    YBP_LIST = [
        "BBBYBBBYBBY", "bbbybbbybby", "11101110110", "0x776", "776",
        "72331477179103127151167191", "51923711131723", "23711131723519",
        "yellowblueprimes", "71791511671917233147103127", "2357",
    ]
    MSL_LIST = [
        "6108766549978798108108736759668", "8108108736759668610876654997879",
        "610876654997879", "8108108736759668", "matrixsumlist",
        "6108766659978798108108737859668",
    ]
    LW_LIST = [
        "ciaobellao", "ciaobella", "theone", "ireallyhopeyouretheone",
        "lastwordsbeforearchichoice"
    ]
    YY_HUMAN = [
        "amigos", "misamigos", "friends", "myfriends", "puzzlepiece", "puzzle",
        "duckrabbit", "betterhalf", "lucy", "halfandbetterhalf"
    ]
    cands = set()
    for y in YBP_LIST[:4]:
        for m in MSL_LIST[:3]:
            for l in LW_LIST[:3]:
                for yy in YY_HUMAN[:4]:
                    cands.add(f"{y}{m}{l}{yy}")
                    cands.add(f"{y} {m} {l} {yy}")
    return cands

# =========================================================================
# EXPERIMENTO 84: amigos_gsmg_helpusbuild
# =========================================================================
def obtener_candidatos_exp84():
    gsmg_phrases = [
        "Globally supporting my generation",
        "globally supporting my generation",
        "globallysupportingmygeneration",
        "Globally Supporting My Generation",
        "GLOBALLY SUPPORTING MY GENERATION",
        "GLOBALLYSUPPORTINGMYGENERATION",
        "helpusbuildit", "help us build it",
        "pleasejusthelpusbuildit", "usguysatgsmg",
        "thatswhatusguysatgsmgaretryingtoaccomplish",
        "worthhundredfourtyoftheinvestment",
        "hundredfourty", "hundred fourty",
        "satoshinakamoto", "satoshi nakamoto", "satoshi",
        "proofofwork", "proof of work",
        "genesisblock", "genesis block", "thetimes03jan2009",
        "block209999", "halving",
        "firstpuzzlepiece", "thefirstpuzzlepiece", "the first puzzle piece",
        "puzzlepiece", "puzzlepiece.mp3", "puzzle.png", "puzzle",
        "theseedisplanted",
        "rabbitsnest", "the rabbits nest", "therabbitsnest",
        "friends", "closefriends", "myclosefriends",
        "bestchance", "myclosefriendshavethebestchance",
    ]
    cands = set(gsmg_phrases)
    for g in gsmg_phrases:
        cands.add(g.lower())
        cands.add(g.upper())
    return cands

# =========================================================================
# EXPERIMENTO 85: 4_angulos_tecnicos_profundos
# =========================================================================
def obtener_candidatos_exp85():
    typo_letters = ["ichu", "ICHU", "ich", "ICH", "chu", "CHU", "uich", "cihu"]
    phrases = [
        "INSTEADOFJUSTWAISTINGYOURLIFETIMEBYHUNTINGFORWORTHLESSPRICESANDTHROPHIESLIKETHIS",
        "INSTEADOFJUSTWASTINGYOURLIFETIMEBYHUNTINGFORWORTHLESSPRIZESANDTROPHIESLIKETHIS",
        "zion", "Zion", "ZION", "seion", "Seion", "SEION",
        "salphaseion", "SalPhaseIon", "salphasezion", "salphase",
        "alphaandomega", "alphaomega", "alphazion", "alpha seion",
        "alphatozion", "fromalphatozion",
        "tradingbot", "arbitrage", "algorithmictrading", "gsmgplatform",
    ]
    cands = set(typo_letters)
    cands.update(phrases)
    for p in phrases:
        cands.add(p.lower())
        cands.add(p.upper())
    return cands

# =========================================================================
# EJECUCIÓN SECUENCIAL 1 POR 1
# =========================================================================
if __name__ == '__main__':
    print("\n=======================================================")
    print(" INICIANDO BATCH EXP 76 AL 85 (1 POR 1)")
    print("=======================================================\n")
    
    experimentos = [
        (76, "experimento_76_zeroed_out_todas_opciones.py", obtener_candidatos_exp76),
        (77, "experimento_77_vic_youwon_door.py", obtener_candidatos_exp77),
        (78, "experimento_78_tablero_14_sad_board.py", obtener_candidatos_exp78),
        (79, "experimento_79_tail64_as_btc_key.py", obtener_candidatos_exp79),
        (80, "experimento_80_vigenere_beaufort_tail64.py", obtener_candidatos_exp80),
        (81, "experimento_81_frente1_salph_inner_profundo.py", obtener_candidatos_exp81),
        (82, "experimento_82_frente2_p32_trailing_profundo.py", obtener_candidatos_exp82),
        (83, "experimento_83_frente3_cosmic_humano.py", obtener_candidatos_exp83),
        (84, "experimento_84_amigos_gsmg_helpusbuild.py", obtener_candidatos_exp84),
        (85, "experimento_85_4_angulos_tecnicos_profundos.py", obtener_candidatos_exp85),
    ]
    
    for exp_id, sname, fn_gen in experimentos:
        print(f"\n---> Procesando Exp {exp_id:03d}...")
        cands = fn_gen()
        print(f"     Candidatos generados: {len(cands)}")
        ejecutar_evaluacion(exp_id, sname, cands)
        
    print("\n=======================================================")
    print(" BATCH EXP 76 AL 85 FINALIZADO EXITOSAMENTE")
    print("=======================================================\n")
