import os
import time
import base64
import hashlib
from Crypto.Cipher import AES
try:
    from puzzles.gsmg_5btc import gsmg_oracle
except ModuleNotFoundError:
    import gsmg_oracle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_ct(fn):
    with open(os.path.join(BASE_DIR, fn), "r", encoding="utf-8") as f:
        return base64.b64decode("".join(f.read().split()))

CT_SAL = load_ct("ct_salphaseion.txt")
CT_COS = load_ct("ct_cosmic.txt")
CT_P32 = load_ct("ct_p32_trailing.txt")

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def sha256_raw(s: str) -> bytes:
    return hashlib.sha256(s.encode("utf-8")).digest()

def main():
    print("=== EXP 464: INVESTIGACIÓN PROFUNDA DE LAS 4 OPCIONES E INVERSIÓN BIDIRECCIONAL ===")

    # -------------------------------------------------------------
    # OPCIÓN 1: La Línea 4 de Fase 3.2 y el Tablero 2x14
    # -------------------------------------------------------------
    # Fila 1: FUBCDORA.LETHI
    # Fila 2: NGKYMVPS.JQZXW
    # Letras nombradas: fubcd (K), oracle (Q), thingky (MVPs)
    # Letras sobrantes: ..JQZXW
    vic = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    r1 = vic[:14]
    r2 = vic[14:]

    cands_op1 = set()
    # 1. Sobrantes y permutaciones
    for left in ["JQZXW", "jqzxw", "..JQZXW", ".JQZXW"]:
        cands_op1.add(left.encode())
        cands_op1.add(sha256_hex(left).encode())
        for tag in ["sadboard", "sad board", "14", "14x14", "1141"]:
            cands_op1.add(f"{left}{tag}".encode())
            cands_op1.add(sha256_hex(f"{left}{tag}").encode())
            cands_op1.add(f"{tag}{left}".encode())
            cands_op1.add(sha256_hex(f"{tag}{left}").encode())

    # 2. Transposición columnar del alfabeto 2x14 (leer por columnas: FN, UG, BK, CY, DM, OV, RP, AS, .., LJ, EQ, TZ, HX, IW)
    col_pairs = [r1[i] + r2[i] for i in range(14)]
    cands_op1.add("".join(col_pairs).encode())
    cands_op1.add(sha256_hex("".join(col_pairs)).encode())
    cands_op1.add("".join(col_pairs).lower().encode())
    cands_op1.add(sha256_hex("".join(col_pairs).lower()).encode())

    # -------------------------------------------------------------
    # OPCIÓN 2: El Baúl Gemelo (p32_trailing vs salph_inner)
    # -------------------------------------------------------------
    # Ambos tienen 80B de payload AES.
    cands_op2 = set()
    salph_salt = CT_SAL[8:16].hex()
    p32_salt = CT_P32[8:16].hex()
    cands_op2.add(salph_salt.encode())
    cands_op2.add(p32_salt.encode())
    cands_op2.add(f"{salph_salt}{p32_salt}".encode())
    cands_op2.add(f"{p32_salt}{salph_salt}".encode())
    cands_op2.add(sha256_hex(salph_salt).encode())
    cands_op2.add(sha256_hex(p32_salt).encode())

    # -------------------------------------------------------------
    # OPCIÓN 3 y 4: Inversión Bidireccional ("Ready Player One / Ir en Reversa")
    # "ourfirsthintisyourlastcommand ... anstoo"
    # "the function of the you is now to return to the source codes"
    # -------------------------------------------------------------
    # Si es BIDIRECCIONAL:
    # 1. Invertir las órdenes de las pistas y comandos:
    # First hint = sha256 de Fase 1 (5ac40783...) o theseedisplanted
    # Last command = HASHTHETEXT o 89727c59...
    # Ans too = ciaobellao o INCASEYOUMANAGETOCRACKTHIS...
    # Al invertir (reverse):
    h_p1 = "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75"
    h_salph = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
    h_p32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
    h_p3 = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"

    m91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
    m91_rev = m91[::-1]

    # Cadenas en reversa exacta ([::-1])
    rev_cmds = [
        "TXETEHTHSAH",  # HASHTHETEXT al revés
        "txetehthsah",
        "detnalpsideeseht",  # theseedisplanted al revés
        "ecafrustercnocabeotsmeestahwhguorhtsmossolbrewolfeht",  # fase 1 al revés
        "ytilasuac",  # causality al revés
        "oalleboaic",  # ciaobellao al revés
        "oalleb oaic",
        "drowssapsiht",  # thispassword al revés
        "tsilmusxirtam",  # matrixsumlist al revés
        "eciohcihcraerofebsdrowtsal",  # lastwordsbeforearchichoice al revés
        "ootdna",  # andtoo al revés
        "oot sna",
        "ootsna",
        m91_rev,
        m91_rev.lower(),
        "FLAHRETTEBDNAFLAH",
        "flahrettebdnaflah",
        h_p1[::-1],
        h_salph[::-1],
        h_p32[::-1],
        h_p3[::-1],
    ]

    cands_rev = set()
    for rc in rev_cmds:
        cands_rev.add(rc.encode())
        cands_rev.add(sha256_hex(rc).encode())
        cands_rev.add(sha256_hex(sha256_hex(rc)).encode())

    # Cruces inversos: lastcommand al reves + firsthint al reves
    for cmd in ["HASHTHETEXT", "hashthetext", h_salph, h_salph[::-1]]:
        for ans in ["ciaobellao", "oalleboaic", m91, m91_rev, "HALFANDBETTERHALF", "flahrettebdnaflah"]:
            for sep in ["", "\n", "enter", "retne"]:
                # Adelante hacia atras y atras hacia adelante
                s_fwd = f"{cmd}{sep}{ans}"
                s_rev = f"{ans}{sep}{cmd}"
                s_full_rev = s_fwd[::-1]
                for x in [s_fwd, s_rev, s_full_rev]:
                    cands_rev.add(x.encode())
                    cands_rev.add(sha256_hex(x).encode())
                    cands_rev.add(sha256_hex(sha256_hex(x)).encode())

    # Reversa de la frase literal "ourfirsthintisyourlastcommand"
    phrase = "ourfirsthintisyourlastcommand"
    cands_rev.add(phrase[::-1].encode())
    cands_rev.add(sha256_hex(phrase[::-1]).encode())

    # shabef invertido: febahs
    for tag in ["febahs", "FEBAHS"]:
        cands_rev.add(f"{tag}{phrase}".encode())
        cands_rev.add(f"{tag}{phrase[::-1]}".encode())
        cands_rev.add(sha256_hex(f"{tag}{phrase}").encode())
        cands_rev.add(sha256_hex(f"{tag}{phrase[::-1]}").encode())

    print(f"Total candidatos Opción 1 (Tablero 2x14): {len(cands_op1)}")
    print(f"Total candidatos Opción 2 (Sales Baúl Gemelo): {len(cands_op2)}")
    print(f"Total candidatos Opciones 3 y 4 (Inversión Bidireccional): {len(cands_rev)}")

    all_cands = cands_op1 | cands_op2 | cands_rev
    print(f"Total general candidatos únicos: {len(all_cands)}")

    t0 = time.time()
    hits, evals = 0, 0
    for pwd in all_cands:
        for tname, ct in [("salph_inner", CT_SAL), ("ct_p32_trailing", CT_P32), ("ct_cosmic", CT_COS)]:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct, pwd, md=md)
                if res and res.get("accepted"):
                    hits += 1
                    print(f"\n[¡¡¡HIT REAL ENCONTRADO!!!] {tname} | md={md} | pwd={pwd!r}")
                    print(f"Texto plano descifrado: {res['pt'][:200]!r}\n")

    print(f"\nFin Exp 464: {evals} evaluaciones AES en {time.time()-t0:.2f}s -> {hits} hits reales.")

if __name__ == "__main__":
    main()

