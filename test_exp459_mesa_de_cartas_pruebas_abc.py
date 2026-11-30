import os
import base64
import hashlib
import itertools
try:
    from puzzles.gsmg_5btc import gsmg_oracle
except ModuleNotFoundError:
    import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_ct(filename):
    with open(os.path.join(BASE_DIR, filename), "r", encoding="utf-8") as f:
        b64 = "".join(f.read().split())
    return base64.b64decode(b64)

CT_SAL = load_ct("ct_salphaseion.txt")
CT_COS = load_ct("ct_cosmic.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")

with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
    SOPA = f.read().strip()

P0, P1_AGDA, P2_CFOB, P3_SHABEF, P4_SHABEF = SOPA.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
FAED = P0[195:]

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def sha256_bytes(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()

def generar_candidatos_prueba_a():
    """
    Prueba A: shabef("our first hint is your last command") + enter + shabef("anstoo")
    Bajo la premisa de igualdad ("Our first hint IS your last command") y re-hasheo maestro.
    """
    cmds = [
        "HASHTHETEXT",
        "hashthetext",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "theseedisplanted",
        "gsmg.io/theseedisplanted",
        "https://gsmg.io/theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "causality",
        "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
        "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "WARNING LOGIC CAN YOU DIG IT",
        "warninglogiccanyoudigit",
        "Yellow has a number and so does blue",
        "yellowhasanumberandsodoesblue",
        "479484",
        "484479",
        "915",
        "159",
        "139178",
        "157208",
        "12121378",
        "12211393",
        "ourfirsthintisyourlastcommand",
        "our first hint is your last command",
        "-41,-17",
        "-41-17",
        "4117",
        "1741",
    ]

    ans_list = [
        "ciaobellao",
        "ciaobella",
        "theone",
        "ireallyhopeyouretheoneciaobellao",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "yourselfself",
        "theentirenessofyourselfself",
        "extinctionoftheentirenessofyourselfself",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "HALFANDBETTERHALF",
        "halfandbetterhalf",
        "THEMATRIXHASYOU",
        "thematrixhasyou",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "anstoo",
        "ans too",
        "answertoo",
        "thispassword",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "3602",
        "yinyang",
    ]

    seps = ["", "\n", "\r\n", "enter", sha256_hex("enter")]
    cands = set()

    for c in cmds:
        hc = sha256_hex(c)
        for a in ans_list:
            ha = sha256_hex(a)
            for sep in seps:
                # 1. shabef(c) + sep + shabef(a)
                s1 = f"{hc}{sep}{ha}"
                cands.add(s1.encode("utf-8"))
                # Re-hash maestro de s1 (hex(sha256(s1)))
                cands.add(sha256_hex(s1).encode("utf-8"))

                # 2. Si c ya era un hash de 64 chars, no doble-hashearlo
                if len(c) == 64:
                    s2 = f"{c}{sep}{ha}"
                    cands.add(s2.encode("utf-8"))
                    cands.add(sha256_hex(s2).encode("utf-8"))
                if len(a) == 64:
                    s3 = f"{hc}{sep}{a}"
                    cands.add(s3.encode("utf-8"))
                    cands.add(sha256_hex(s3).encode("utf-8"))
                if len(c) == 64 and len(a) == 64:
                    s4 = f"{c}{sep}{a}"
                    cands.add(s4.encode("utf-8"))
                    cands.add(sha256_hex(s4).encode("utf-8"))

                # 3. Texto plano unido y luego hasheado una sola vez (y re-hasheado)
                s_plain = f"{c}{sep}{a}"
                h_plain = sha256_hex(s_plain)
                cands.add(h_plain.encode("utf-8"))
                cands.add(sha256_hex(h_plain).encode("utf-8"))

            # 4. Digests binarios crudos (32B + 32B -> sha256 hex)
            b_raw = sha256_bytes(c.encode("utf-8")) + sha256_bytes(a.encode("utf-8"))
            cands.add(hashlib.sha256(b_raw).hexdigest().encode("utf-8"))
            b_raw_nl = sha256_bytes(c.encode("utf-8")) + b"\n" + sha256_bytes(a.encode("utf-8"))
            cands.add(hashlib.sha256(b_raw_nl).hexdigest().encode("utf-8"))

    return cands

def generar_candidatos_prueba_b():
    """
    Prueba B: Anomalías deliberadas del Monólogo del Arquitecto (1539 chars)
    combinadas con las 3 etiquetas reales de sopa_salphaseion_cruda.txt
    (matrixsumlist, lastwordsbeforearchichoice, thispassword) y Yellow/Blue.
    """
    yb_vals = [
        "", "479484", "484479", "915", "159", "24", "139178", "157208",
        "12121378", "12211393", "fff2003f48cc", "3f48ccfff200", "86851591", "10195"
    ]
    msl_vals = [
        "", "matrixsumlist", DBBI, FAED, "196", "14", "91", "570", "765", "1075"
    ]
    archi_vals = [
        "ciaobellao",
        "ciaobella",
        "yourselfself",
        "theentirenessofyourselfself",
        "extinctionoftheentirenessofyourselfself",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "ireallyhopeyouretheoneciaobellao",
        "youyou",
        "youyouhaventansweredmyquestion",
        "returntothesourcecodes",
        "reinsertingtheprimebasics",
        "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
        "23167",
        "hundredfourtyoftheinvestment",
        "lastwordsbeforearchichoice",
        P1_AGDA,
        "1741",
    ]
    tail_vals = [
        "",
        "thispassword",
        P2_CFOB,
        "3602",
        "yinyang",
        "HALFANDBETTERHALF",
        "halfandbetterhalf",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    ]

    cands = set()
    for y, m, a, t in itertools.product(yb_vals, msl_vals, archi_vals, tail_vals):
        joined = f"{y}{m}{a}{t}"
        if not joined:
            continue
        cands.add(joined.encode("utf-8"))
        h1 = sha256_hex(joined)
        cands.add(h1.encode("utf-8"))
        cands.add(sha256_hex(h1).encode("utf-8"))

        # Variante con cada ingrediente no vacío hasheado antes (shabef)
        parts = [p for p in (y, m, a, t) if p]
        if len(parts) >= 2:
            h_parts = "".join(sha256_hex(p) for p in parts)
            cands.add(h_parts.encode("utf-8"))
            cands.add(sha256_hex(h_parts).encode("utf-8"))

    return cands

def generar_candidatos_prueba_c():
    """
    Prueba C: Tablero VIC / Ajedrez de Fase 3.2 ('A fubcd-king & oracle-queen, thingky mvps,
    on a sad board but as wide as the first one seen') + Plantilla de Fase 3.
    """
    m91_up = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    m91_lo = m91_up.lower()
    vic_key = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    fen_p3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    fen_board = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"

    # En la pista: "fubcd-king & oracle-queen, thingky mvps, on a sad board"
    # En código SalPhaseIon (a=1..i=9), "sad" -> s no está, pero en hex "sad" / "bad" / "dad" o filas del VIC:
    # Fila 0: FUBCDORA (fubcd + ora)
    # Fila 1: .LETHINGKY (oracle cruza ORA + CLE; thingky)
    # Fila 4: MVPS.JQZXW (mvps)
    # Resto no nombrado en la frase: ".J", "QZXW" -> JQZXW!
    # O las letras sobrantes del tablero VIC al quitar FUBCD, ORACLE, THINGKY, MVPS:
    # De FUBCDORA.LETHINGKYMVPS.JQZXW quitando F,U,B,C,D,O,R,A,L,E,T,H,I,N,G,K,Y,M,V,P,S quedan: "..JQZXW" o "JQZXW"!
    board_pieces = [
        "JQZXW", "jqzxw", ".JQZXW", "..JQZXW",
        "FUBCDORA.LETHINGKYMVPS.JQZXW", "fubcdora.lethingkymvps.jqzxw",
        "FUBCDORACLETHINGKYMVPS", "fubcdoraclethingkymvps",
        "fubcdkingoraclequeenthingkymvps",
        "KQ", "kq", "KkQq",
        fen_p3, fen_board,
        "1141", "cp1141", "THEMATRIXHASYOU", "thematrixhasyou",
        "HALFANDBETTERHALF", "halfandbetterhalf",
        m91_up, m91_lo,
        "ciaobellao", "yourselfself",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
    ]

    cands = set()
    # 1. Individuales y pares/tripletes estilo Fase 3.2 /(aa,connected enf)
    for r in range(1, 4):
        for comb in itertools.permutations(board_pieces[:16], r):
            s = "".join(comb)
            cands.add(s.encode("utf-8"))
            cands.add(sha256_hex(s).encode("utf-8"))
            s_lo = s.lower()
            cands.add(s_lo.encode("utf-8"))
            cands.add(sha256_hex(s_lo).encode("utf-8"))

    # 2. Combinaciones con M91 y hashes de fase
    for p1 in [m91_up, m91_lo, "HALFANDBETTERHALF", "halfandbetterhalf", "ciaobellao", "THEMATRIXHASYOU"]:
        for p2 in board_pieces:
            for p3 in ["", "ciaobellao", "JQZXW", "jqzxw", fen_p3, "14x14", "8x8", "sad"]:
                s = f"{p1}{p2}{p3}"
                cands.add(s.encode("utf-8"))
                h = sha256_hex(s)
                cands.add(h.encode("utf-8"))
                cands.add(sha256_hex(h).encode("utf-8"))

    return cands

def run_suite(name, cands, targets):
    print(f"\n=== EJECUTANDO {name}: {len(cands)} candidatos únicos ===")
    hits = 0
    evals = 0
    for pwd in cands:
        for t_name, ct in targets:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"[¡HIT REAL!] Target={t_name} MD={md} PWD={pwd!r}")
                    print(f"Plaintext ({len(res['pt'])} B): {res['pt'][:200]!r}")
    print(f"Resultado {name}: {evals} evaluaciones AES -> {hits} aciertos reales (0 falsos positivos).")
    return evals, hits

if __name__ == "__main__":
    cands_a = generar_candidatos_prueba_a()
    cands_b = generar_candidatos_prueba_b()
    cands_c = generar_candidatos_prueba_c()

    targets_all = [
        ("salph_inner", CT_SAL),
        ("ct_cosmic", CT_COS),
        ("ct_p32_trailing", CT_P32),
    ]

    e_a, h_a = run_suite("PRUEBA A (shabef igualdad + re-hasheo)", cands_a, targets_all)
    e_b, h_b = run_suite("PRUEBA B (Monólogo Arquitecto + Etiquetas Sopa)", cands_b, [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL)])
    e_c, h_c = run_suite("PRUEBA C (Tablero VIC JQZXW + FEN + M91)", cands_c, [("ct_p32_trailing", CT_P32), ("salph_inner", CT_SAL)])
    print(f"\nTOTAL GENERAL EXP 459: {e_a + e_b + e_c} evaluaciones AES | Hits reales: {h_a + h_b + h_c}")
