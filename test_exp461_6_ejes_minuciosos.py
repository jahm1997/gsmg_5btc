import os
import time
import base64
import hashlib
import itertools
import numpy as np
from PIL import Image
from Crypto.Cipher import AES
try:
    from puzzles.gsmg_5btc import gsmg_oracle
except ModuleNotFoundError:
    import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_ct(filename):
    with open(os.path.join(BASE_DIR, filename), "r", encoding="utf-8") as f:
        return base64.b64decode("".join(f.read().split()))

CT_SAL = load_ct("ct_salphaseion.txt")
CT_COS = load_ct("ct_cosmic.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")

ADDR_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
ADDR_BH   = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
MSL = "6108766549978798108108736759668"

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def sha256_raw(s: str) -> bytes:
    return hashlib.sha256(s.encode("utf-8")).digest()

def pbkdf2_decrypt(ct, pwd_bytes, salt, iterations, md="sha256"):
    dk = hashlib.pbkdf2_hmac(md, pwd_bytes, salt, iterations, dklen=48)
    key, iv = dk[:32], dk[32:48]
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct[16:])
    return gsmg_oracle.evaluar_plaintext_crudo(pt) if hasattr(gsmg_oracle, "evaluar_plaintext_crudo") else _check_pkcs7(pt)

def _check_pkcs7(pt: bytes):
    if not pt:
        return False, b""
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        body = pt[:-pad]
        if len(body) == 0:
            return False, b""
        # Oraculo estricto: >= 24 chars ASCII consecutivos imprimibles o entropia claramente baja
        run, max_run = 0, 0
        for b in body:
            if 32 <= b < 127 or b in (9, 10, 13):
                run += 1
                if run > max_run: max_run = run
            else:
                run = 0
        if max_run >= 24 or len(body) >= 32 and sum(32 <= b < 127 for b in body) / len(body) >= 0.85:
            return True, body
    return False, b""

def eval_aes_list(label, cands, targets):
    t0 = time.time()
    hits, evals = 0, 0
    for pwd in cands:
        for tname, ct in targets:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"  [¡HIT AES!] {label} | {tname} | {md} | pwd={pwd!r} | pt={res['pt'][:160]!r}")
    print(f"  -> {label}: {len(cands)} cands, {evals} evals en {time.time()-t0:.2f}s -> {hits} hits.")
    return evals, hits

def eval_secp_list(label, priv_cands):
    t0 = time.time()
    hits = 0
    for priv in priv_cands:
        if len(priv) != 32:
            continue
        matched, target_label = gsmg_oracle.check_secp256k1_privkey(priv)
        if matched:
            hits += 1
            print(f"  [¡HIT SECP256K1!] {label} | {target_label} | key={priv.hex()}")
    print(f"  -> {label} (secp256k1): {len(priv_cands)} llaves probadas en {time.time()-t0:.2f}s -> {hits} hits.")
    return len(priv_cands), hits

def run_eje1_pbkdf2():
    print("\n[EJE 1] Verificación PBKDF2 con candidatos limpios de MESA_DE_CARTAS_GSMG.md")
    cands_str = [
        "HASHTHETEXT",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5",
        "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        f"479484{MSL}ciaobellao",
        f"479484{MSL}ciaobellaoyinyang",
        "thispassword", "lastwordsbeforearchichoice", "matrixsumlist",
        "HALFANDBETTERHALF", "ciaobellao", "yourselfself",
    ]
    evals, hits = 0, 0
    t0 = time.time()
    for s in cands_str:
        for pwd in (s.encode(), sha256_hex(s).encode()):
            for tname, ct in [("salph_inner", CT_SAL), ("ct_cosmic", CT_COS), ("ct_p32_trailing", CT_P32)]:
                salt = ct[8:16]
                for md in ("sha256", "sha512"):
                    for iters in (1000, 10000):
                        evals += 1
                        ok, body = pbkdf2_decrypt(ct, pwd, salt, iters, md=md)
                        if ok:
                            hits += 1
                            print(f"  [¡HIT PBKDF2!] {tname} md={md} iter={iters} pwd={pwd!r} pt={body[:120]!r}")
    print(f"  -> EJE 1 PBKDF2: {evals} evals en {time.time()-t0:.2f}s -> {hits} hits.")
    return evals, hits

def run_eje2_onchain():
    print("\n[EJE 2] Verificación On-Chain: 1GSMG1JC9w... (Half) y 17ucy1K9ZU... (Better Half)")
    tx2020 = "2aa9a4a9"
    tx2024 = "88cdb3cdca12b471551b1b26188508a14ca5fd8a415223ffb7c190381c9b9df3"
    items = [
        ADDR_HALF, ADDR_BH,
        f"{ADDR_HALF}{ADDR_BH}", f"{ADDR_BH}{ADDR_HALF}",
        tx2024, tx2020,
        "500705530", "125649674", "375055856",
        "1.25649674", "3.75055856", "5.00705530",
        "halfandbetterhalf", "HALFANDBETTERHALF",
    ]
    cands = set()
    for it in items:
        cands.add(it.encode())
        h = sha256_hex(it)
        cands.add(h.encode())
        cands.add(sha256_hex(h).encode())
    return eval_aes_list("EJE 2 (On-chain)", cands, [("salph_inner", CT_SAL), ("ct_cosmic", CT_COS), ("ct_p32_trailing", CT_P32)])

def run_eje3_p32_y_salph_hermanos():
    print("\n[EJE 3] Auditoría 80B hermanos: ct_p32_trailing vs salph_inner")
    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    bases = [
        f"{m91}{ADDR_HALF}{ADDR_BH}",
        f"{ADDR_HALF}{ADDR_BH}{m91}",
        f"HALFANDBETTERHALF{ADDR_HALF}{ADDR_BH}",
        f"halfandbetterhalf{ADDR_HALF}{ADDR_BH}",
        f"{ADDR_HALF}+{ADDR_BH}",
        f"{ADDR_HALF}:{ADDR_BH}",
        "5.00705530", "2.5", "1.25", "thepriceisinhalf", "halfandbetterhalf",
    ]
    cands = set()
    for b in bases:
        cands.add(b.encode())
        h = sha256_hex(b)
        cands.add(h.encode())
        cands.add(sha256_hex(h).encode())
    return eval_aes_list("EJE 3 (80B hermanos)", cands, [("ct_p32_trailing", CT_P32), ("salph_inner", CT_SAL)])

def run_eje4_white_red_poema():
    print("\n[EJE 4] Idea Nueva 1: El par sin usar del Poema #1710 ('Roses are White but often Red')")
    img = np.array(Image.open(os.path.join(BASE_DIR, "gsmg_repo", "puzzle.png")).convert("RGB"))
    red_mask = (img[:, :, 0] > 200) & (img[:, :, 1] < 50) & (img[:, :, 2] < 50)
    red_rows = np.where(red_mask.mean(axis=1) > 0.5)[0]
    red_h = int(red_rows.max() - red_rows.min() + 1) if len(red_rows) else 15
    red_px = int(red_mask.sum())
    print(f"  Medición real puzzle.png: franja roja y={red_rows.min()}..{red_rows.max()} (alto={red_h} px, {red_px} px rojos #ED1C24)")

    # White=85 (o 86 con #FEFEFE), Red=15 (o 2333/69 por resistencias White=9 -> 23, Red=2 -> 3)
    wr_vals = [
        "8515", "1585", "8615", "1586", "92", "29", "233", "323", "69", "96",
        "854", "485", "15705", "431", "43", "9246", "233713", "6991", "9169",
        "white85red15", "whitered", "rosesarewhitebutoftenred",
        "ed1c24", "ffffffed1c24", "ed1c24ffffff", "fff2003f48cc",
    ]
    cands = set()
    for wr in wr_vals:
        cands.add(wr.encode())
        cands.add(sha256_hex(wr).encode())
        for combo in [
            f"{wr}{MSL}ciaobellao",
            f"479484{wr}{MSL}ciaobellao",
            f"479484{MSL}ciaobellao{wr}",
            f"{wr}479484{MSL}ciaobellao",
            f"479484{MSL}{wr}ciaobellao",
        ]:
            cands.add(combo.encode())
            h = sha256_hex(combo)
            cands.add(h.encode())
            cands.add(sha256_hex(h).encode())
    return eval_aes_list("EJE 4 (White/Red Poema #1710)", cands, [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32)])

def run_eje5_theory_of_everything():
    print("\n[EJE 5] Idea Nueva 2: Camino Alternativo #8354 ('Theory of Everything')")
    toe_terms = [
        "theoryofeverything", "thetheoryofeverything", "Theory of Everything", "The Theory of Everything",
        "stephenhawking", "stephenwilliamhawking", "hawking", "einstein", "heisenberg", "schrodinger",
        "dirac", "feynman", "planck", "bekenstein", "yangmills", "stringtheory", "mtheory", "quantumgravity",
        "42", "-42", "137", "1/137", "0.0072973525693", "137.035999", "6.62607015e-34", "1.054571817e-34",
        "299792458", "6.67430e-11", "E=mc2", "E=mc^2", "emc2", "Gmunu=8piTmunu", "S=klnW",
        "42140", "14042", "42*140", "5880", "heisenberg42", "42heisenberg",
        "answertoonlythispuzzlebutnothingelse", "theanswertolifetheuniverseandeverything",
        "42theanswertolifetheuniverseandeverything",
    ]
    aes_cands = set()
    priv_cands = set()
    for t in toe_terms:
        aes_cands.add(t.encode())
        h_hex = sha256_hex(t)
        aes_cands.add(h_hex.encode())
        aes_cands.add(sha256_hex(h_hex).encode())
        priv_cands.add(sha256_raw(t))
        priv_cands.add(sha256_raw(h_hex))
        # Integer scalar if numeric
        if t.lstrip("-").isdigit():
            val = abs(int(t))
            if val > 0:
                priv_cands.add(val.to_bytes(32, "big"))

    e_aes, h_aes = eval_aes_list("EJE 5 (TOE AES)", aes_cands, [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32)])
    e_sec, h_sec = eval_secp_list("EJE 5 (TOE Direct Key)", priv_cands)
    return e_aes + e_sec, h_aes + h_sec

def run_eje6_close_friends_2026():
    print("\n[EJE 6] Idea Nueva 3: Pista #66573/#66574 (2026-07-13 'My close friends...')")
    cf_terms = [
        "thevenusproject", "venusproject", "jacquefresco", "resourcebasedeconomy", "rbe",
        "nijntje", "miffy", "dickbruna", "utrecht", "holland", "netherlands",
        "thematrix", "thematrixreloaded", "mrrobot", "elliotalderson", "fsociety",
        "logic", "thewarning", "waynegardiner", "strictlyrhythm", "1990",
        "followthewhiterabbit", "nineyearsofchaosended", "onemysteryremains",
        "bip360", "BIP360", "p2mr", "quantum", "qubits", "afewstablequbits",
        "gsmg", "gsmg.io", "meganigma", "sowut", "betterhalf", "halfandbetterhalf",
        "myclosefriends", "secretinmyhead", "tinyfraction", "notafraction",
    ]
    aes_cands = set()
    priv_cands = set()
    for t in cf_terms:
        aes_cands.add(t.encode())
        h_hex = sha256_hex(t)
        aes_cands.add(h_hex.encode())
        aes_cands.add(sha256_hex(h_hex).encode())
        priv_cands.add(sha256_raw(t))
        priv_cands.add(sha256_raw(h_hex))

    e_aes, h_aes = eval_aes_list("EJE 6 (Close Friends AES)", aes_cands, [("ct_cosmic", CT_COS), ("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32)])
    e_sec, h_sec = eval_secp_list("EJE 6 (Close Friends Direct Key)", priv_cands)
    return e_aes + e_sec, h_aes + h_sec

if __name__ == "__main__":
    t_total = time.time()
    print("=== EXP 461: AUDITORIA MINUCIOSA DE LOS 6 EJES ===")
    r1 = run_eje1_pbkdf2()
    r2 = run_eje2_onchain()
    r3 = run_eje3_p32_y_salph_hermanos()
    r4 = run_eje4_white_red_poema()
    r5 = run_eje5_theory_of_everything()
    r6 = run_eje6_close_friends_2026()
    tot_e = sum(r[0] for r in (r1, r2, r3, r4, r5, r6))
    tot_h = sum(r[1] for r in (r1, r2, r3, r4, r5, r6))
    print(f"\n=== RESUMEN EXP 461: {tot_e} evaluaciones totales en {time.time()-t_total:.2f}s -> {tot_h} hits reales ===")

