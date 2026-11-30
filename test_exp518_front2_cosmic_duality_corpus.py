#!/usr/bin/env python3
"""
Exp 518 (Frente 2): Barrido exhaustivo del ensayo 'The Unity of Opposites' (lineas 31-287)
y del corpus completo de 'Cosmic Duality' (texto.txt, 5467 lineas) contra:
- ct_salphaseion.txt (salph_inner, 80B)
- ct_p32_trailing.txt (p32_trailing, 80B)
- ct_cosmic.txt (cosmic, 1344B)
Incluye control positivo obligatorio sobre ct_phase2.txt y ct_phase32.txt.
"""

import base64
import hashlib
import re
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def run_positive_controls():
    ct_p2 = load_ct("ct_phase2.txt")
    k_p2 = hashlib.sha256(b"causality").hexdigest().encode("ascii")
    res_p2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, k_p2, md="sha256")
    assert res_p2 is not None, "Control positivo Phase 2 fallo"

    ct_p32 = load_ct("ct_phase32.txt")
    k_p32 = hashlib.sha256(
        b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    ).hexdigest().encode("ascii")
    res_p32 = gsmg_oracle.evaluar_candidato_aes(ct_p32, k_p32, md="sha256")
    assert res_p32 is not None, "Control positivo Phase 3.2 fallo"
    print(f"[OK] Controles positivos verificados: Phase2={res_p2['racha']} chars, Phase3.2={res_p32['racha']} chars")


def main():
    t0 = time.time()
    run_positive_controls()

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]

    lines = (BASE_DIR / "texto.txt").read_text(encoding="utf-8", errors="ignore").splitlines()
    essay_text = " ".join(lines[30:287])
    full_text = " ".join(lines)

    # Normalizar guiones de fin de linea OCR
    essay_text = re.sub(r"-\s+", "", essay_text)
    full_text = re.sub(r"-\s+", "", full_text)

    essay_tokens = [w.lower() for w in re.findall(r"[A-Za-z]{2,}", essay_text)]
    full_tokens = set(w.lower() for w in re.findall(r"[A-Za-z]{4,}", full_text))

    # Bigramas y trigramas del ensayo 'The Unity of Opposites'
    essay_ngrams = set(w for w in essay_tokens if len(w) >= 3)
    for i in range(len(essay_tokens) - 1):
        essay_ngrams.add(essay_tokens[i] + essay_tokens[i + 1])
        essay_ngrams.add(essay_tokens[i] + " " + essay_tokens[i + 1])
    for i in range(len(essay_tokens) - 2):
        essay_ngrams.add(essay_tokens[i] + essay_tokens[i + 1] + essay_tokens[i + 2])

    # Receta Cosmica: variantes con los n-gramas unicos del ensayo (solo sin espacios para combinatoria limpia)
    essay_clean_tokens = set(w for w in essay_tokens if len(w) >= 4)
    recipe_cands = set()
    prefixes = [
        "4794846108766549978798108108736759668ciaobellao",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoice",
        "theoneandonlymatrixsumlistlastwords",
        "theoneandonlymatrixsumlist",
    ]
    for pref in prefixes:
        for tok in essay_clean_tokens:
            recipe_cands.add(pref + tok)

    all_strings = full_tokens | essay_ngrams | recipe_cands
    # Generar passphrases crudas y sha256_hex
    passphrases = set()
    for s in all_strings:
        b = s.encode("utf-8")
        passphrases.add(b)
        passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    print(
        f"Tokens libro (>=4): {len(full_tokens)} | N-gramas ensayo: {len(essay_ngrams)} | "
        f"Recetas ensayo: {len(recipe_cands)} | Strings unicos: {len(all_strings)} | "
        f"Passphrases totales (raw+sha256): {len(passphrases)}"
    )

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

    elapsed = time.time() - t0
    print("=== RESULTADOS EXP 518 (FRENTE 2: CORPUS COSMIC DUALITY + UNITY OF OPPOSITES) ===")
    print(f"Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {len(hits)}")
    print(f"Tiempo: {elapsed:.2f}s")


if __name__ == "__main__":
    main()
