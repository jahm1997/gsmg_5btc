"""
Exp 731 — Verificación Quirúrgica de:
1. Teclado físico QWERTY / Numpad 1..9 ("the I and W are below" / "magic keypads" / "in front of your eyes")
   sobre dbbi (91 chars en {a..i}) y faed (570 chars en {a..i}).
2. Decodificación por bloques fijos Base-9 (2 dígitos -> 0..80 y 3 dígitos -> 0..728) sobre faed (570 = 285x2 = 190x3)
   y dbbi (91 -> 90 tras DEL/zero-out de 1 char, o S661 -> 660 = 330x2 = 220x3), sin violar la Ley de Cierre EXP 586
   (que cerró BigInt único sobre dbbi).
3. Recetas AES Pre-YinYang (3 ingredientes, SIN yinyang), basadas en la confirmación de Jrk en #39237 (2025-04-28):
   - @silver_anth: "is yinyang found after decoding an AES ciphertext?"
   - @SoWut (Jrk): "It's the next phase, but I await the day someone finally gets there."
"""

import os
import sys
import base64
import hashlib
from collections import Counter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import (
    cargar_4_candados,
    evaluar_candidato_aes,
    check_secp256k1_privkey,
    racha_imprimible,
)


def verificar_controles():
    with open(os.path.join(BASE_DIR, "ct_phase32.txt"), "rb") as f:
        ct_p32 = base64.b64decode(b"".join(f.read().split()))
    pw_p32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    r1 = evaluar_candidato_aes(ct_p32, hashlib.sha256(pw_p32.encode()).hexdigest().encode())
    assert r1 and r1.get("accepted"), "Fallo control positivo ct_phase32"

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    pw_p2 = "causality"
    r2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(pw_p2.encode()).hexdigest().encode())
    assert r2 and r2.get("accepted"), "Fallo control positivo ct_phase2"
    print("[OK] Controles positivos ct_phase2 y ct_phase32 superados.")


def main():
    verificar_controles()

    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa = f.read().strip()

    s_dbbi = sopa[:91]
    s_faed = sopa[195:765]
    s_661 = s_dbbi + s_faed
    assert len(s_dbbi) == 91 and len(s_faed) == 570 and len(s_661) == 661

    candados = cargar_4_candados(BASE_DIR)
    # Solo evaluamos los 3 candados auténticos del autor (excluyendo ct_urlblob retirado)
    targets = {
        k: v for k, v in candados.items()
        if k in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")
    }

    derived_candidates = set()

    # =========================================================================
    # PARTE 1: TECLADO QWERTY ("the I and W are below") Y NUMPAD 3x3 (1..9 = a..i)
    # =========================================================================
    # En un teclado QWERTY, las columnas 1..9 (a..i) tienen debajo 3 filas de letras:
    # Fila 1 (top):    1:Q, 2:W, 3:E, 4:R, 5:T, 6:Y, 7:U, 8:I, 9:O (y 0:P)
    # Fila 2 (home):   1:A, 2:S, 3:D, 4:F, 5:G, 6:H, 7:J, 8:K, 9:L
    # Fila 3 (bottom): 1:Z, 2:X, 3:C, 4:V, 5:B, 6:N, 7:M, 8:,  9:.
    qwerty_rows = [
        "qwertyuio",
        "asdfghjkl",
        "zxcvbnmp.",
    ]

    # 1A. Mapeo directo de cada letra a..i a la fila 1 (qwertyuio), fila 2 (asdfghjkl), fila 3
    for r_idx, row_map in enumerate(qwerty_rows):
        trans = str.maketrans("abcdefghi", row_map)
        d_q = s_dbbi.translate(trans)
        f_q = s_faed.translate(trans)
        derived_candidates.add(d_q)
        derived_candidates.add(f_q)

    # 1B. Pares (col, row) o (row, col) en faed (570 = 285 pares) y dbbi (90 pares)
    # En Numpad / Teléfono (T9 / Tap code 1..9):
    # Si un par (c1, c2) codifica (columna 1..9, fila 1..3 mod 3):
    for name_blk, blk in [("faed", s_faed), ("dbbi_90_drop_first", s_dbbi[1:]), ("dbbi_90_drop_last", s_dbbi[:-1])]:
        pairs = [blk[i:i+2] for i in range(0, len(blk), 2)]
        # Modo 1: c1 = col (0..8), c2 = row (ord(c2)-ord('a')) % 3
        s_cr = "".join(qwerty_rows[(ord(p[1]) - 97) % 3][ord(p[0]) - 97] for p in pairs)
        # Modo 2: c1 = row % 3, c2 = col (0..8)
        s_rc = "".join(qwerty_rows[(ord(p[0]) - 97) % 3][ord(p[1]) - 97] for p in pairs)
        derived_candidates.add(s_cr)
        derived_candidates.add(s_rc)

    # =========================================================================
    # PARTE 2: BLOQUES FIJOS DE 2 Y 3 DÍGITOS EN BASE-9 (0..80 y 0..728) SOBRE faed (570)
    # =========================================================================
    # En Base-9 (a=0..i=8 o a=1..i=9 con i->0):
    # Un par de símbolos en Base-9 da un entero en 0..80 (exactamente el rango de ASCII imprimible!).
    best_runs = []
    for map_name, digit_map in [
        ("0_to_8", {chr(97 + k): k for k in range(9)}),
        ("8_to_0", {chr(97 + k): 8 - k for k in range(9)}),
        ("1_to_9_mod9", {chr(97 + k): (k + 1) % 9 for k in range(9)}),
        ("fefefe_parity", {chr(97 + k): k % 2 for k in range(9)}),
    ]:
        if map_name == "fefefe_parity":
            continue
        # Pares de 2 dígitos en Base 9 (valor 0..80) sobre faed (285 pares) y dbbi[:-1] / dbbi[1:] (45 pares)
        for blk_label, blk in [("faed", s_faed), ("dbbi_head90", s_dbbi[:-1]), ("dbbi_tail90", s_dbbi[1:])]:
            vals_2 = [
                digit_map[blk[i]] * 9 + digit_map[blk[i + 1]]
                for i in range(0, len(blk), 2)
            ]
            # Probar offsets ASCII estándar: +32 (espacio..p), +45 (-..}), +47 (/..DEL), +48 (0..~)
            for off in (0, 32, 43, 45, 47, 48):
                b_out = bytes((v + off) % 256 for v in vals_2)
                run = racha_imprimible(b_out)
                best_runs.append((run, f"{blk_label}_2dig_{map_name}_off{off}", b_out[:48]))
                if off >= 32:
                    derived_candidates.add(b_out.decode("latin1"))

        # Triples de 3 dígitos en Base 9 (valor 0..728 -> mod 256 o div/mod) sobre faed (570 = 190 triples)
        for blk_label, blk in [("faed", s_faed), ("dbbi_head90", s_dbbi[:-1]), ("dbbi_tail90", s_dbbi[1:])]:
            vals_3 = [
                digit_map[blk[i]] * 81 + digit_map[blk[i + 1]] * 9 + digit_map[blk[i + 2]]
                for i in range(0, len(blk), 3)
            ]
            b_mod256 = bytes(v % 256 for v in vals_3)
            derived_candidates.add(b_mod256.decode("latin1", errors="ignore"))

    best_runs.sort(key=lambda x: x[0], reverse=True)
    print(f"[INFO] Top 3 rachas en bloques de 2 dígitos Base-9: {[(r, lbl) for r, lbl, _ in best_runs[:3]]}")

    # =========================================================================
    # PARTE 3: RECETAS PRE-YINYANG (3 INGREDIENTES SIN YINYANG, SEGÚN #39237)
    # =========================================================================
    # En #39237 Jrk confirma que yinyang es la SIGUIENTE FASE después de descifrar un AES.
    # Por tanto, probamos combinaciones exactas de los 3 ingredientes previos:
    #   1. yellowblueprimes (Fase 0 / Poema 2020: Yellow has a number and so does Blue + Primes)
    #   2. matrixsumlist (Fase 0 sumas de filas y columnas)
    #   3. lastwordsbeforearchichoice (Fase 3.2 final del Arquitecto)
    # Y las instrucciones de salph_inner (thispassword, enter, ourfirsthintisyourlastcommand, anstoo).

    # Calculemos todos los números canónicos posibles de "Yellow has a number and so does Blue" + Primes:
    # En Fase 0 (24 celdas de color en múltiplos de 8: 8*k para k=1..24):
    # - 15 azules (#3F48CC -> bit 1), 9 amarillas (#FFF200 -> bit 0)
    # - k (1..24) de amarillas: {5, 9, 10, 15, 18, 19, 21, 22, 24} (primos en k: {5, 19}, suma=24 o concat="519")
    # - k (1..24) de azules: {1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23} (primos en k: {2, 3, 7, 11, 13, 17, 23})
    # - Hex color: Yellow = FFF200 (dec 16773632), Blue = 3F48CC (dec 4147404), Red = ED1C24, White = FFFFFF / FEFEFE (16711422)
    # - Longitudes de onda / números de color o conteos: Yellow=9, Blue=15 (o en puzzle.png con conejo: Yellow=14, Blue=10)
    ybp_candidates = [
        "yellowblueprimes",
        "111101110011110110010010",
        "f73d92",
        "0xf73d92",
        "16203154",
        "51923711131723",
        "23711131723519",
        "519",
        "23711131723",
        "915",
        "159",
        "1410",
        "1014",
        "9152357",
        "14102357",
        "2357",
        "fff2003f48cc",
        "3f48ccfff200",
        "11110",
        "101010",
        "42",
        "104",
        "fefefe",
    ]

    msl_candidates = [
        "matrixsumlist",
        "6108766549978798108108736759668",
        "610876654997879",
        "8108108736759668",
        "6108766659978798108108737859668",
        "6509",
        "43251",
        "1317313",
        "218",
        "109",
    ]

    lwb_candidates = [
        "lastwordsbeforearchichoice",
        "ciaobellao",
        "ciaobella",
        "theone",
        "goodluckneverthelessireallyhopeyouretheoneciaobellao",
        "asYouadequatelyputtheproblemischoice".lower(),
        "theproblemischoice",
        "problemischoice",
        "choice",
    ]

    # Combinaciones de 3 ingredientes (Pre-YinYang) con separadores "", "\n", " ", "enter"
    for ybp in ybp_candidates:
        for msl in msl_candidates:
            for lwb in lwb_candidates:
                for sep in ("", "\n", " "):
                    c_123 = f"{ybp}{sep}{msl}{sep}{lwb}"
                    derived_candidates.add(c_123)
                    # También con "thispassword" o "enter" al final (como indica la sopa antes de salph_inner)
                    derived_candidates.add(f"{c_123}{sep}thispassword")
                    derived_candidates.add(f"{c_123}{sep}enter")
                    derived_candidates.add(f"{c_123}{sep}anstoo")

    # Además, combinaciones directas para salph_inner según su envoltura literal en la sopa:
    # [matrixsumlist] + [lastwordsbeforearchichoice] + [thispassword] + [ourfirsthintisyourlastcommand] + [enter] + [anstoo]
    first_hints = [
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",  # Hint #1 ever (#225, 2019-04-22)
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",               # Preimage of Hint #1
        "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
        "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtherado",
        "yellowhasanumberandsodoesblue",
        "gobacktothefirstpuzzlepiecewithoutfurtherado",
        "hashthetext",
        "HASHTHETEXT",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "theseedisplanted",
        "causality",
        "giveit=givetit",
        "givetit",
        "firstorzero",
        "first",
    ]

    for fh in first_hints:
        derived_candidates.add(fh)
        h_fh = hashlib.sha256(fh.encode("utf-8")).hexdigest()
        derived_candidates.add(h_fh)
        for prefix in ("", "thispassword", "shabef", "enter"):
            for suffix in ("", "enter", "anstoo", "thispassword"):
                derived_candidates.add(f"{prefix}{fh}{suffix}")
                derived_candidates.add(f"{prefix}{h_fh}{suffix}")
                # Y si "anstoo" significa concatenar "ans" (la respuesta de la Fase 3.2 o Fase 1) también:
                for ans in (
                    "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
                    "250f37726d6862939f723df4f9ef7fde7262b0bfa0bb0ef905a170c993c0ce4c",
                    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
                    "causality",
                ):
                    h_ans = hashlib.sha256(ans.encode("utf-8")).hexdigest()
                    derived_candidates.add(f"{fh}{ans}")
                    derived_candidates.add(f"{h_fh}{h_ans}")
                    derived_candidates.add(f"{h_fh}{ans}")

    candidates = sorted(c for c in derived_candidates if c)
    print(f"[INFO] Total de candidatos quirúrgicos Exp 731 a evaluar: {len(candidates)}")

    hits_aes = []
    hits_secp = []

    for cand in candidates:
        b_cand = cand.encode("latin1", errors="ignore")
        h1_raw = hashlib.sha256(b_cand).digest()
        h1_hex = h1_raw.hex().encode("ascii")

        # Chequeo secp256k1 directo
        ok, wallet = check_secp256k1_privkey(h1_raw)
        if ok:
            hits_secp.append((cand, "sha256_raw", wallet))
            print(f"[!!!] SECP256K1 HIT: {cand} -> {wallet}")

        # Chequeo AES-256-CBC contra los 3 candados del autor (raw y sha256_hex)
        for ct_name, ct_bytes in targets.items():
            for mode_pw, pw_bytes in (("raw", b_cand), ("sha256_hex", h1_hex)):
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md="sha256")
                if res and res.get("accepted"):
                    hits_aes.append((ct_name, cand, mode_pw, res.get("tipo")))
                    print(f"[!!!] AES HIT: {ct_name} | {cand} ({mode_pw}) -> {res.get('tipo')}")

    print(f"[RESUMEN EXP 731] Candidatos: {len(candidates)} | Hits AES: {len(hits_aes)} | Hits SECP256K1: {len(hits_secp)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
