#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 625 (Hal Finney / RPOW / Bitcoin v0.1):
Evalúa las cadenas de Bitcoin v0.1 (main.cpp) y RPOW (keygen.c / dbproof.c),
direcciones de Hal Finney + HALF + LUCY, variantes con inversión de bits (#8446),
reversa de caracteres/palabras, cápsula shabef y running-key sobre dbbi y faed,
contra ct_salphaseion.txt, ct_p32_trailing.txt y ct_cosmic.txt.
"""
import os
import sys
import json
import base64
import hashlib
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from gsmg_oracle import cargar_4_candados, evaluar_candidato_aes, racha_imprimible


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def bit_rev8(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def index_of_coincidence(seq: str) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def run_positive_controls() -> None:
    controls = [
        ("ct_phase2.txt", b"causality"),
        ("ct_phase32.txt", b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ]
    for fname, pw in controls:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            ct_raw = base64.b64decode(b"".join(f.read().split()))
        res = evaluar_candidato_aes(ct_raw, sha256_hex(pw).encode("utf-8"), md="sha256")
        if not res or res.get("tipo") != "ASCII_TEXT":
            raise RuntimeError(f"Control positivo FALLÓ para {fname}: {res}")
        print(f"  [OK] Control positivo {fname}: {res['tipo']} (racha={res.get('racha')})")


def build_byte_candidates() -> list[bytes]:
    HAL_ADDR = "1Q2TWHE3GMdB6BZKafqwxXtWAWgFt5Jvm3"
    HALF_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
    LUCY_ADDR = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

    base_strings = [
        "Subsidy is cut in half every 4 years",
        "// Subsidy is cut in half every 4 years",
        "// Subsidy is cut in half every 4 years.",
        "half",
        "hal finney",
        "Hal Finney",
        "HAL F.",
        "rpow",
        "RPOW",
        "reusable proofs of work",
        "Reusable Proofs of Work",
        "keygen.c",
        "dbproof.c",
        "main.cpp",
        "Require dp and dq to be exactly half the modulus len",
        "cryddit",
        "metzdowd",
        "fran finney",
        "half and better half",
        HAL_ADDR,
        HALF_ADDR,
        LUCY_ADDR,
        HAL_ADDR + HALF_ADDR,
        HAL_ADDR + LUCY_ADDR,
        HALF_ADDR + LUCY_ADDR,
        LUCY_ADDR + HALF_ADDR,
        HAL_ADDR + HALF_ADDR + LUCY_ADDR,
        HALF_ADDR + LUCY_ADDR + HAL_ADDR,
        "GSMGIO5BTCPUZZLECHALLENGE" + LUCY_ADDR,
        "GSMGIO5BTCPUZZLECHALLENGE" + HAL_ADDR,
    ]

    # Normalizaciones + reversas (caracteres y palabras)
    text_variants: list[str] = []
    for s in base_strings:
        no_sp = "".join(ch for ch in s if ch.isalnum())
        word_rev = " ".join(s.split()[::-1])
        for v in (s, s.lower(), no_sp, no_sp.lower(), s[::-1], s.lower()[::-1], word_rev, word_rev.lower()):
            text_variants.append(v)

    text_variants = list(dict.fromkeys(text_variants))

    raw_candidates: list[bytes] = []
    seen: set[bytes] = set()

    def add_b(b: bytes) -> None:
        if b not in seen:
            seen.add(b)
            raw_candidates.append(b)

    first_hints = [
        b"theseedisplanted",
        b"theflowerblossomsthroughwhatseemstobeaconcretesurface",
        sha256_hex(b"theflowerblossomsthroughwhatseemstobeaconcretesurface").encode("utf-8"),
        b"HASHTHETEXT",
    ]

    for tv in text_variants:
        tb = tv.encode("utf-8")
        inv_b = bytes((~x) & 0xFF for x in tb)
        rev_b = bytes(bit_rev8(x) for x in tb)
        inv_rev_b = bytes(bit_rev8((~x) & 0xFF) for x in tb)
        hex_rev_0x = ("0x" + tv[::-1].encode("utf-8").hex()).encode("utf-8")

        for item in (tb, inv_b, rev_b, inv_rev_b, inv_b.hex().encode("utf-8"), rev_b.hex().encode("utf-8"), hex_rev_0x):
            add_b(item)
            hi = sha256_hex(item).encode("utf-8")
            add_b(hi)
            for fh in first_hints:
                hfh = sha256_hex(fh).encode("utf-8")
                for sep in (b"", b"\n", b"enter"):
                    add_b(hfh + sep + hi)
                    add_b(sha256_hex(hfh + sep + hi).encode("utf-8"))

    return raw_candidates


def test_running_key_on_blocks(raw_candidates: list[bytes]) -> None:
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi, faed = bloques["dbbi"], bloques["faed"]

    best_ic_26 = (0.0, "", "")
    best_ic_9 = (0.0, "", "")
    # Usar solo los primeros ~250 textos ASCII base para running-key (evitar explosión en 6000 hashes)
    ascii_keys = [c for c in raw_candidates[:250] if len(c) >= 4]

    for bname, block in (("dbbi", dbbi), ("faed", faed)):
        b9 = [ord(c) - ord("a") for c in block]
        b_bytes = block.encode("ascii")
        for kb in ascii_keys:
            kn = len(kb)
            kv9 = [kb[i % kn] % 9 for i in range(len(block))]
            kv26 = [kb[i % kn] % 26 for i in range(len(block))]
            klabel = kb[:30].decode("latin1")
            for mname, out9 in (
                ("vig9", "".join(chr(ord("a") + (b - k) % 9) for b, k in zip(b9, kv9))),
                ("bea9", "".join(chr(ord("a") + (k - b) % 9) for b, k in zip(b9, kv9))),
            ):
                ic9 = index_of_coincidence(out9)
                if ic9 > best_ic_9[0]:
                    best_ic_9 = (ic9, f"{bname}_{mname}_{klabel}", out9[:50])
            for mname, out26 in (
                ("vig26", "".join(chr(ord("a") + (b - k) % 26) for b, k in zip(b9, kv26))),
                ("bea26", "".join(chr(ord("a") + (k - b) % 26) for b, k in zip(b9, kv26))),
            ):
                ic26 = index_of_coincidence(out26)
                if ic26 > best_ic_26[0]:
                    best_ic_26 = (ic26, f"{bname}_{mname}_{klabel}", out26[:50])
            xor_b = bytes(b_bytes[i] ^ kb[i % kn] for i in range(len(block)))
            if racha_imprimible(xor_b) >= 16:
                print(f"  [!] XOR racha >= 16 en {bname} con {klabel!r}: {xor_b[:60]!r}")

    print(f"[*] Running-key max IC mod26: {best_ic_26[0]:.4f} ({best_ic_26[1]})")
    print(f"[*] Running-key max IC mod9 : {best_ic_9[0]:.4f} ({best_ic_9[1]})")


def main() -> None:
    print("[*] Verificando controles positivos...")
    run_positive_controls()

    cands = build_byte_candidates()
    print(f"[*] Candidatos únicos generados: {len(cands)}")
    test_running_key_on_blocks(cands)

    candados = cargar_4_candados(BASE_DIR)
    targets = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]

    hits = []
    total_ops = 0
    for idx, pw_b in enumerate(cands, 1):
        for tname in targets:
            for md in ("sha256", "md5"):
                total_ops += 1
                res = evaluar_candidato_aes(candados[tname], pw_b, md=md)
                if res and res.get("tipo") in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                    hits.append((tname, md, pw_b[:60], res))
                    print(f"[!!! HIT REAL !!!] {tname} ({md}) pw={pw_b[:60]!r} -> {res}")
        if idx % 2000 == 0:
            print(f"    Progreso: {idx}/{len(cands)} ({total_ops} ops AES)...")

    print(f"[*] Finalizado EXP 625 (Hal Finney / RPOW). Ops AES: {total_ops} | Hits reales: {len(hits)}")


if __name__ == "__main__":
    main()
