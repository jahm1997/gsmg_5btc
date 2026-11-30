#!/usr/bin/env python3
"""
Exp 525 (Lectura literal de la sopa completa sin descartar 'thispassword' ni 'enter' + Hints 2026):
En lugar de asumir que 'thispassword' (cfob) y 'enter' (abba2) son solo instrucciones meta,
este script evalua la cadena completa de bloques decodificados de SalPhaseIon en su orden
exacto:
  [abba1: matrixsumlist] -> [agda: lastwordsbeforearchichoice] -> [cfob: thispassword] ->
  [shabef ourfirsthintisyourlastcommand] -> [abba2: enter] -> [shabef anstoo]
combinando tanto los NOMBRES literales como sus VALORES resueltos (y aplicando shabef=sha256
a los segmentos indicados por 'shabef'), ademas de las pistas oficiales de 2026 de Naddiseo/hints
(2026-01-01 'tiny hint' / 1..5 puntos / 42 y 2026-07-12 'close friends' / numeros amigos 220,284).
Incluye controles positivos obligatorios sobre Phase 2 y Phase 3.2.
"""

import base64
import hashlib
import itertools
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def run_positive_controls():
    ct_p2 = load_ct("ct_phase2.txt")
    k_p2 = sha256_hex("causality").encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, k_p2, md="sha256")
    assert res_p2 is not None, "Control positivo Phase 2 fallo"

    ct_p32 = load_ct("ct_phase32.txt")
    k_p32 = sha256_hex("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, k_p32, md="sha256")
    assert res_p32 is not None, "Control positivo Phase 3.2 fallo"
    print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")


def main():
    t0 = time.time()
    run_positive_controls()

    # 1. Variantes por ranura en el orden exacto de la sopa:
    s1_msl = ["", "matrixsumlist", "6108766549978798108108736759668"]
    s2_lwb = ["", "lastwordsbeforearchichoice", "ciaobellao", "theone"]
    s3_tpw = [
        "thispassword",
        sha256_hex("thispassword"),
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    ]
    s4_fh = [
        "ourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand",
        sha256_hex("ourfirsthintisyourlastcommand"),
        sha256_hex("followtherabbit"),
        sha256_hex("theseedisplanted"),
        sha256_hex("gsmg.io/theseedisplanted"),
    ]
    s5_ent = ["enter", "\n", ""]
    s6_ans = [
        "",
        "anstoo",
        "shabefanstoo",
        sha256_hex("anstoo"),
        sha256_hex("theseedisplanted"),
        sha256_hex("causality"),
    ]

    cands = set()

    # A) Cadena completa y subcadenas que incluyen explicitamente Slot 3 (thispassword)
    for msl in s1_msl:
        for lwb in s2_lwb:
            for tpw in s3_tpw:
                for fh in s4_fh:
                    for ent in s5_ent:
                        for ans in s6_ans:
                            s = f"{msl}{lwb}{tpw}{fh}{ent}{ans}"
                            if s:
                                cands.add(s)

    # B) Lectura literal de los 6 bloques decodificados de la sopa con separadores ("", " ", "\n", "z")
    literal_parts = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "shabefourfirsthintisyourlastcommand",
        "enter",
        "shabefanstoo",
    ]
    literal_parts_clean = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "enter",
        "anstoo",
    ]
    for sep in ("", " ", "\n", "z"):
        cands.add(sep.join(literal_parts))
        cands.add(sep.join(literal_parts_clean))
        cands.add(sep.join(literal_parts[:4]))
        cands.add(sep.join(literal_parts_clean[:4]))

    # C) Pistas oficiales 2026 (Naddiseo/hints) en la Receta Cosmica y directas
    hints_2026 = [
        "tinyhint", "tiny hint", "<3", "12345", ". .. ... .... .....", "...............",
        "makethebestofeverything", "everything", "theoryofeverything", "42",
        "closefriends", "myclosefriends", "220284", "284220", "220", "284",
        "tinyfraction", "hundredfourty", "140", "mrrobot", "france", "ciao",
    ]
    ybp_bases = ["yellowblueprimes", "479484", "159", "915", "2476"]
    msl_bases = ["matrixsumlist", "6108766549978798108108736759668"]
    lwb_bases = ["lastwordsbeforearchichoice", "ciaobellao", "theone"]

    for h26 in hints_2026:
        cands.add(h26)
        for ybp in ybp_bases:
            for msl in msl_bases:
                for lwb in lwb_bases:
                    cands.add(f"{ybp}{msl}{lwb}{h26}")
                    cands.add(f"{ybp} {msl} {lwb} {h26}")

    passphrases = set()
    for s in cands:
        b = s.encode("utf-8")
        passphrases.add(b)
        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    print(f"Strings candidatos: {len(cands)} | Passphrases unicas (raw+sha256): {len(passphrases)}")

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]

    evals = 0
    hits = []
    for pw in sorted(passphrases):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    hits.append((ct_name, md, pw[:80], res))
                    print(f"[HIT] {ct_name} ({md}) pw={pw[:60]} -> {res}")

    print("=== RESULTADOS EXP 525 (SECUENCIA COMPLETA DE LA SOPA CON THISPASSWORD/ENTER + HINTS 2026) ===")
    print(f"Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {len(hits)}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
