import os
import base64
import hashlib
import time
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

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def sha256_bytes(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()

def get_candidates_a_focused():
    """
    Prueba A enfocado: shabef('our first hint is your last command') + enter + shabef('anstoo')
    Directo a salph_inner (el candado donde está escrita la frase).
    """
    cmds = [
        "HASHTHETEXT", "hashthetext",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "theseedisplanted", "gsmg.io/theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "causality", "eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "WARNING LOGIC CAN YOU DIG IT", "warninglogiccanyoudigit",
        "Yellow has a number and so does blue", "yellowhasanumberandsodoesblue",
        "479484", "484479", "915", "159", "139178", "157208",
        "-41,-17", "4117", "1741"
    ]
    ans_list = [
        "ciaobellao", "ciaobella", "theone",
        "ireallyhopeyouretheoneciaobellao",
        "yourselfself", "extinctionoftheentirenessofyourselfself",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "HALFANDBETTERHALF", "halfandbetterhalf",
        "THEMATRIXHASYOU", "thematrixhasyou",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "anstoo", "answertoo", "thispassword", "lastwordsbeforearchichoice", "matrixsumlist", "3602"
    ]
    seps = ["", "\n", "\r\n", "enter", sha256_hex("enter")]
    cands = set()

    for c in cmds:
        hc = sha256_hex(c)
        for a in ans_list:
            ha = sha256_hex(a)
            for sep in seps:
                s1 = f"{hc}{sep}{ha}"
                cands.add(s1.encode("utf-8"))
                cands.add(sha256_hex(s1).encode("utf-8"))
                if len(c) == 64:
                    s2 = f"{c}{sep}{ha}"
                    cands.add(s2.encode("utf-8"))
                    cands.add(sha256_hex(s2).encode("utf-8"))
                if len(a) == 64:
                    s3 = f"{hc}{sep}{a}"
                    cands.add(s3.encode("utf-8"))
                    cands.add(sha256_hex(s3).encode("utf-8"))
                s_plain = f"{c}{sep}{a}"
                h_plain = sha256_hex(s_plain)
                cands.add(h_plain.encode("utf-8"))
                cands.add(sha256_hex(h_plain).encode("utf-8"))
            b_raw = sha256_bytes(c.encode("utf-8")) + sha256_bytes(a.encode("utf-8"))
            cands.add(hashlib.sha256(b_raw).hexdigest().encode("utf-8"))
            b_raw_nl = sha256_bytes(c.encode("utf-8")) + b"\n" + sha256_bytes(a.encode("utf-8"))
            cands.add(hashlib.sha256(b_raw_nl).hexdigest().encode("utf-8"))
    return cands

def get_candidates_b_focused():
    """
    Prueba B: Cortes clave del Monólogo + Etiquetas Sopa para ct_cosmic y salph_inner.
    """
    yb_vals = ["", "479484", "484479", "915", "159", "139178", "157208", "fff2003f48cc", "3f48ccfff200"]
    msl_vals = ["", "matrixsumlist", "196", "14", "91", "570"]
    archi_vals = [
        "ciaobellao", "ciaobella", "yourselfself", "theentirenessofyourselfself",
        "extinctionoftheentirenessofyourselfself",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "ireallyhopeyouretheoneciaobellao", "youyou",
        "lastwordsbeforearchichoice", P1_AGDA, "1741"
    ]
    tail_vals = ["", "thispassword", P2_CFOB, "3602", "HALFANDBETTERHALF", "halfandbetterhalf"]
    cands = set()
    for y, m, a, t in itertools.product(yb_vals, msl_vals, archi_vals, tail_vals):
        joined = f"{y}{m}{a}{t}"
        if not joined:
            continue
        cands.add(joined.encode("utf-8"))
        h1 = sha256_hex(joined)
        cands.add(h1.encode("utf-8"))
        cands.add(sha256_hex(h1).encode("utf-8"))
        parts = [p for p in (y, m, a, t) if p]
        if len(parts) >= 2:
            h_parts = "".join(sha256_hex(p) for p in parts)
            cands.add(h_parts.encode("utf-8"))
            cands.add(sha256_hex(h_parts).encode("utf-8"))
    return cands

def get_candidates_c_focused():
    """
    Prueba C: JQZXW (sobrantes del VIC) + M91 + FEN + ajedrez para ct_p32_trailing.
    """
    m91_up = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    m91_lo = m91_up.lower()
    fen_p3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    fen_b = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2"
    keys = [
        "JQZXW", "jqzxw", ".JQZXW", "..JQZXW",
        "FUBCDORA.LETHINGKYMVPS.JQZXW", "fubcdora.lethingkymvps.jqzxw",
        "FUBCDORACLETHINGKYMVPS", "fubcdoraclethingkymvps",
        "KQ", "kq", "sad", "1141", "cp1141", "THEMATRIXHASYOU", "thematrixhasyou",
        "HALFANDBETTERHALF", "halfandbetterhalf", "ciaobellao", "yourselfself"
    ]
    cands = set()
    for k in keys:
        cands.add(k.encode("utf-8"))
        cands.add(sha256_hex(k).encode("utf-8"))
        for m in [m91_up, m91_lo, "HALFANDBETTERHALF", "halfandbetterhalf"]:
            for comb in [f"{k}{m}", f"{m}{k}", f"{k}{fen_p3}", f"{fen_p3}{k}", f"{k}{fen_b}", f"{m}{k}{fen_p3}"]:
                cands.add(comb.encode("utf-8"))
                h = sha256_hex(comb)
                cands.add(h.encode("utf-8"))
                cands.add(sha256_hex(h).encode("utf-8"))
    return cands

def evaluate_suite(name, cands, targets, max_print=5):
    print(f"\n>> {name}: {len(cands)} candidatos únicos contra {len(targets)} targets.")
    t0 = time.time()
    hits = 0
    evals = 0
    for i, pwd in enumerate(cands):
        if (i + 1) % 5000 == 0:
            print(f"   [{i+1}/{len(cands)}] {evals} evals... ({time.time()-t0:.1f}s)")
        for t_name, ct in targets:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"\n[!!! HIT CONFIRMADO !!!] Target={t_name} MD={md} PWD={pwd!r}")
                    print(f"Plaintext: {res['pt'][:200]!r}\n")
    dt = time.time() - t0
    print(f">> Fin {name}: {evals} evaluaciones en {dt:.1f}s ({evals/max(dt,0.01):.0f} evals/s) -> {hits} hits.")
    return evals, hits

if __name__ == "__main__":
    t_start = time.time()
    print("=== INICIANDO EVALUACION RAPIDA EXP 459 ===")
    
    # 1. Prueba A: SalPhaseIon Inner (el candado de shabef y la frase)
    ca = get_candidates_a_focused()
    ea, ha = evaluate_suite("PRUEBA A (shabef / igualdad / rehash sobre salph_inner)", ca, [("salph_inner", CT_SAL)])
    
    # 2. Prueba C: P32 Trailing (el candado del VIC y ajedrez)
    cc = get_candidates_c_focused()
    ec, hc = evaluate_suite("PRUEBA C (JQZXW / VIC / Ajedrez sobre ct_p32_trailing)", cc, [("ct_p32_trailing", CT_P32)])
    
    # 3. Prueba B: Monólogo Arquitecto + Etiquetas sobre ct_cosmic y salph_inner
    cb = get_candidates_b_focused()
    eb, hb = evaluate_suite("PRUEBA B (Arquitecto / Sopa sobre ct_cosmic + salph_inner)", cb, [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL)])
    
    total_e = ea + eb + ec
    total_h = ha + hb + hc
    print(f"\n==========================================")
    print(f"TOTAL EXPERIMENTO 459: {total_e} evaluaciones AES en {time.time()-t_start:.1f}s")
    print(f"HITS REALES ENCONTRADOS: {total_h}")
    print(f"==========================================")

