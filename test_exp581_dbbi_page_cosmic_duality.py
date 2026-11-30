"""
EXP 581: Cruce Estricto de dbbi (Anclas 'PAGE', 'THREE', 'ACTOR' y 63 Tokens)
con el Libro Físico Cosmic Duality (ISBN 0809465175, Páginas 1-146, Capítulos y Texto de Página 63).
Protocolo estricto de ingeniería /strict-compliance con controles positivos y de ablación.
"""

import base64
import hashlib
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def run_controls():
    print("=" * 80)
    print("=== [0] CONTROLES POSITIVOS Y DE ABLACION (STRICT COMPLIANCE) ===")
    print("=" * 80)

    # Positive controls
    r2 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase2.txt"),
        hashlib.sha256(b"causality").hexdigest().encode(),
        md="sha256",
    )
    r32 = gsmg_oracle.evaluar_candidato_aes(
        load_ct("ct_phase32.txt"),
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
        md="sha256",
    )
    assert r2 and r2["racha"] == 648, f"ct_phase2 fail {r2}"
    assert r32 and r32["racha"] == 447, f"ct_phase32 fail {r32}"
    print(f"  [CTRL 1a PASS] ct_phase2 racha={r2['racha']}")
    print(f"  [CTRL 1b PASS] ct_phase32 racha={r32['racha']}")

    # Control 2: Oráculo rechaza contraseñas inválidas
    dummy = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_cosmic.txt"), b"invalid_random_string_12345", md="sha256")
    assert dummy is None
    print("  [CTRL 2 PASS] Oráculo rechaza falsos positivos de forma determinista")

    # Ablation 1: Preservación de sensibilidad del oráculo
    bad_key = hashlib.sha256(b"causality_corrupted").hexdigest().encode()
    r_bad = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), bad_key, md="sha256")
    assert r_bad is None
    print("  [ABL 1 PASS] Modificación unitaria de clave de control anula desencriptado exitoso")


def generate_passphrases() -> set[bytes]:
    book_metadata = {
        "title": "Cosmic Duality",
        "publisher": "Time-Life Books",
        "year": 1991,
        "isbn": ["0809465175", "9780809465170", "0-8094-6517-5"],
        "pages": 146,
        "chapters": [
            "The Primal Division",
            "Forces in the Balance",
            "Dance of the Opposites",
            "The Two Who Are One",
        ],
    }

    anchors_found = ["PAGE", "THREE", "ACTOR", "RENT", "FEED", "TONE", "RAIL", "SLAM"]

    candidates = set()

    # A. Metadatos generales del libro
    for isbn in book_metadata["isbn"]:
        candidates.add(isbn)
    candidates.add("cosmicduality")
    candidates.add("cosmic_duality")
    candidates.add("cosmic duality")
    candidates.add("timelife")
    candidates.add("time-life")
    candidates.add("1991")
    candidates.add("146")

    for ch in book_metadata["chapters"]:
        candidates.add(ch.lower().replace(" ", ""))
        candidates.add(ch.lower().replace(" ", "_"))
        candidates.add(ch.lower())
        candidates.add(ch.upper())

    # B. Palabras ancla de dbbi y combinaciones
    for w in anchors_found:
        candidates.add(w.lower())
        candidates.add(w.upper())

    for w1 in anchors_found:
        for w2 in anchors_found:
            if w1 != w2:
                candidates.add(f"{w1.lower()}{w2.lower()}")
                candidates.add(f"{w1.lower()}_{w2.lower()}")

    # C. Barrido de páginas 1 a 146 combinadas con 'page' y anclas
    for p in range(1, 147):
        candidates.add(f"page{p}")
        candidates.add(f"page {p}")
        candidates.add(f"page_{p}")
        candidates.add(f"p{p}")
        candidates.add(f"p_{p}")
        candidates.add(f"PAGE{p}")
        for w in ["page", "three", "actor", "genesis"]:
            candidates.add(f"{w}{p}")
            candidates.add(f"{w}_{p}")
            candidates.add(f"{w}_p{p}")
            candidates.add(f"p{p}_{w}")

    # D. Palabras clave de la Página 63 del libro (donde se habla de Genesis, Gnosis, Adam, Eve)
    p63_words = [
        "genesis", "gnosis", "adam", "eve", "psyche", "allegory",
        "selfdiscovery", "self-discovery", "adamandeve", "adameve"
    ]
    for pw in p63_words:
        candidates.add(pw)
        candidates.add(f"page63_{pw}")
        candidates.add(f"p63_{pw}")
        candidates.add(f"page63{pw}")

    # E. Receta Cósmica canónica (Punto 5 del mapa)
    ybp = "479484"
    msl_num = "6108766549978798108108736759668"
    msl_lit = "matrixsumlist"
    cb = "ciaobellao"

    recipe_bases = [
        f"{ybp}{msl_num}{cb}",
        f"{ybp}{msl_lit}{cb}",
        f"{ybp}_{msl_lit}_{cb}",
        f"{ybp}_{msl_num}_{cb}"
    ]

    final_passphrases = set()

    for c in list(candidates):
        # Raw string
        b = c.encode("utf-8")
        final_passphrases.add(b)
        final_passphrases.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        final_passphrases.add(hashlib.md5(b).hexdigest().encode("ascii"))

        # Receta cósmica cruzada
        for rb in recipe_bases:
            r1 = f"{rb}{c}".encode("utf-8")
            r2 = f"{c}{rb}".encode("utf-8")
            r3 = f"{rb}_{c}".encode("utf-8")
            final_passphrases.add(r1)
            final_passphrases.add(r2)
            final_passphrases.add(r3)
            final_passphrases.add(hashlib.sha256(r1).hexdigest().encode("ascii"))
            final_passphrases.add(hashlib.sha256(r2).hexdigest().encode("ascii"))

    return final_passphrases


def main():
    t_start = time.time()
    print("Hola jahm1997!")
    run_controls()

    print("\n" + "=" * 80)
    print("=== [1] GENERACION DE PASSPHRASES: METADATOS, PAGINAS Y RECETA COSMICA ===")
    print("=" * 80)

    pws = generate_passphrases()
    print(f"Total passphrases únicas generadas: {len(pws)}")

    cts = [
        ("ct_cosmic.txt", load_ct("ct_cosmic.txt")),
        ("ct_salphaseion.txt", load_ct("ct_salphaseion.txt")),
        ("ct_p32_trailing.txt", load_ct("ct_p32_trailing.txt")),
    ]

    total_evals = len(pws) * len(cts) * 2
    print(f"Total evaluaciones criptográficas: {total_evals} (3 CTs x 2 KDFs)")

    print("\n" + "=" * 80)
    print("=== [2] EVALUACION CRIPTOGRAFICA EN ORACULO AES (gsmg_oracle) ===")
    print("=" * 80)

    hits_found = 0
    t0_eval = time.time()
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits_found += 1
                    print(f"\n  [¡¡ORACLE HIT!!] {cname} | KDF={md} | pw={pw[:64]}...")
                    print(f"    Resultado: {res}")

    t_eval = time.time() - t0_eval
    print(f"\nEvaluación en Oráculo completada en {t_eval:.2f}s | Hits encontrados: {hits_found}")

    print("\n" + "=" * 80)
    print(f"EXP 581 COMPLETADO en {time.time() - t_start:.2f}s (Hits={hits_found})")
    print("=" * 80)


if __name__ == "__main__":
    main()
