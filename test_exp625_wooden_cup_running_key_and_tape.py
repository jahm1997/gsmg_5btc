#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 625: "La Copa de Madera" — dbbi (91) & faed (570) como cinta perforada (tape-walker),
selector de fila, y running-key polialfabético sobre el equipaje de Fases 0->3.2
(incluyendo 0x736B... Genesis hex, Genesis ASCII, FEN, M91 y architect_full_monologue.txt).
"""
import os
import sys
import json
import base64
import random
import hashlib
import itertools
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from gsmg_oracle import cargar_4_candados, evaluar_candidato_aes, racha_imprimible


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def index_of_coincidence(seq: str) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts = Counter(seq)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def run_positive_controls() -> None:
    controls = [
        ("ct_phase2.txt", "causality"),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"),
    ]
    for fname, pw in controls:
        with open(os.path.join(BASE_DIR, fname), "rb") as f:
            ct_raw = base64.b64decode(b"".join(f.read().split()))
        res = evaluar_candidato_aes(ct_raw, sha256_hex(pw).encode("utf-8"), md="sha256")
        if not res or res.get("tipo") != "ASCII_TEXT":
            raise RuntimeError(f"Control positivo FALLÓ para {fname}: {res}")
        print(f"  [OK] Control positivo {fname}: {res['tipo']} (racha={res.get('racha')})")


def load_sources() -> tuple[str, str, str]:
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    with open(os.path.join(BASE_DIR, "architect_full_monologue.txt"), "r", encoding="utf-8") as f:
        monologue = f.read().strip()
    return bloques["dbbi"], bloques["faed"], monologue


def build_tapes(monologue: str) -> tuple[dict[str, str], list[str]]:
    F0 = "theseedisplanted"
    F0_URL = "gsmg.io/theseedisplanted"
    F1 = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
    F2 = "causality"
    GENESIS_HEX = "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
    GENESIS_HEX_NO0X = GENESIS_HEX[2:]
    GENESIS_ASCII = "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks"
    GENESIS_ASCII_REV = GENESIS_ASCII[::-1]
    FEN = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    F3_PART = "SafenetLunaHSM11110" + GENESIS_HEX + FEN
    F3_FULL = F2 + F3_PART
    F32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    BEAUFORT_KEY = "THEMATRIXHASYOU"
    VIC_KEY = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
    CIAO = "ciaobellao"
    SALTO = "HASHTHETEXT"

    rows_9 = [F0, F1, F2, F3_PART, F32, BEAUFORT_KEY, VIC_KEY, M91, CIAO]
    intertwined_7 = "".join(
        "".join(t) for t in itertools.zip_longest(F0, F1, F2, F3_FULL, F32, M91, SALTO, fillvalue="")
    )

    tapes = {
        "F0_F32_full": F0 + F1 + F2 + F3_PART + F32,
        "F1_F32_full": F1 + F2 + F3_PART + F32,
        "F0_F32_plus_M91": F0 + F1 + F2 + F3_PART + F32 + M91,
        "F0_URL_F32": F0_URL + F1 + F2 + F3_PART + F32,
        "GENESIS_HEX_140": GENESIS_HEX,
        "GENESIS_HEX_138": GENESIS_HEX_NO0X,
        "GENESIS_ASCII": GENESIS_ASCII,
        "GENESIS_ASCII_REV": GENESIS_ASCII_REV,
        "FEN": FEN,
        "F3_FULL_227": F3_FULL,
        "F32_62": F32,
        "M91": M91,
        "MONOLOGUE_1539": monologue,
        "INTERTWINED_7": intertwined_7,
        "EQ_F2_NUMS": "2324240822515-16",
    }
    return tapes, rows_9


def tape_walk(digits: list[int], tape: str, wrap: bool = True) -> str:
    if not tape:
        return ""
    out = []
    pos = 0
    n = len(tape)
    for d in digits:
        pos = (pos + d) % n if wrap else pos + d
        if pos >= n:
            break
        out.append(tape[pos])
    return "".join(out)


def row_select(digits: list[int], rows: list[str], one_based: bool = True) -> str:
    out = []
    for i, d in enumerate(digits):
        r_idx = (d - 1) if one_based else d
        if 0 <= r_idx < len(rows):
            row = rows[r_idx]
            out.append(row[i % len(row)])
    return "".join(out)


def running_key_family(block: str, key_str: str) -> list[tuple[str, str]]:
    """Aplica Vigenère, Beaufort, Variant Beaufort en mod 9 (a..i), mod 26 (A..Z) y XOR."""
    results = []
    if not key_str:
        return results
    kn = len(key_str)

    # 1. mod 9 sobre a..i -> a..i (y 0..8 -> dígitos '0'..'8' / '1'..'9')
    b_vals_9 = [ord(c) - ord("a") for c in block]
    k_vals_9 = [ord(key_str[i % kn]) % 9 for i in range(len(block))]
    k_vals_9_hex = [
        int(key_str[i % kn], 16) % 9 if key_str[i % kn] in "0123456789abcdefABCDEF" else ord(key_str[i % kn]) % 9
        for i in range(len(block))
    ]

    for kname, kv in [("ord%9", k_vals_9), ("hex%9", k_vals_9_hex)]:
        vig = "".join(chr(ord("a") + (b - k) % 9) for b, k in zip(b_vals_9, kv))
        bea = "".join(chr(ord("a") + (k - b) % 9) for b, k in zip(b_vals_9, kv))
        var = "".join(chr(ord("a") + (b + k) % 9) for b, k in zip(b_vals_9, kv))
        results.extend([
            (f"mod9_{kname}_vig", vig),
            (f"mod9_{kname}_bea", bea),
            (f"mod9_{kname}_var", var),
        ])

    # 2. mod 26 (a..z)
    k_vals_26 = [ord(key_str[i % kn].lower()) - ord("a") if key_str[i % kn].isalpha() else ord(key_str[i % kn]) % 26 for i in range(len(block))]
    vig26 = "".join(chr(ord("a") + (b - k) % 26) for b, k in zip(b_vals_9, k_vals_26))
    bea26 = "".join(chr(ord("a") + (k - b) % 26) for b, k in zip(b_vals_9, k_vals_26))
    var26 = "".join(chr(ord("a") + (b + k) % 26) for b, k in zip(b_vals_9, k_vals_26))
    results.extend([("mod26_vig", vig26), ("mod26_bea", bea26), ("mod26_var", var26)])

    # 3. XOR ASCII
    xor_bytes = bytes((ord(b) ^ ord(key_str[i % kn])) for i, b in enumerate(block))
    if racha_imprimible(xor_bytes) >= 16:
        results.append(("xor_ascii", xor_bytes.decode("latin1")))

    return results


def main() -> None:
    print("[*] Verificando controles positivos...")
    run_positive_controls()

    dbbi, faed, monologue = load_sources()
    tapes, rows_9 = build_tapes(monologue)
    candados = cargar_4_candados(BASE_DIR)
    targets = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]

    extracted: dict[str, str] = {}
    ic_anomalies: list[tuple[float, str, str]] = []

    # 1. Tape-walker & Row-selector sobre dbbi (91) y faed (570)
    for bname, bstr in [("dbbi", dbbi), ("dbbi_rev", dbbi[::-1]), ("faed", faed), ("faed_rev", faed[::-1])]:
        d_1_9 = [ord(c) - ord("a") + 1 for c in bstr]
        d_0_8 = [ord(c) - ord("a") for c in bstr]

        for tname, tval in tapes.items():
            for dname, dlist in [("1_9", d_1_9), ("0_8", d_0_8)]:
                for wrap in (True, False):
                    res = tape_walk(dlist, tval, wrap=wrap)
                    if len(res) >= 16:
                        label = f"tape_{bname}_{dname}_{'wrap' if wrap else 'nowrap'}_{tname}"
                        extracted[label] = res
                        ic = index_of_coincidence(res.lower())
                        if ic >= 0.062 and len(res) >= 32:
                            ic_anomalies.append((ic, label, res[:60]))

        extracted[f"rowsel_{bname}_1_9"] = row_select(d_1_9, rows_9, one_based=True)
        extracted[f"rowsel_{bname}_0_8"] = row_select(d_0_8, rows_9, one_based=False)

    # 2. Running-key sobre dbbi y faed
    for bname, bstr in [("dbbi", dbbi), ("faed", faed)]:
        for tname, tval in tapes.items():
            for mode_name, out in running_key_family(bstr, tval):
                label = f"rk_{bname}_{tname}_{mode_name}"
                extracted[label] = out
                ic = index_of_coincidence(out.lower())
                # En mod 9 el IC esperado uniforme es 1/9 = 0.1111; en mod 26 es 0.0385 (inglés >= 0.062)
                if mode_name.startswith("mod26") and ic >= 0.062:
                    ic_anomalies.append((ic, label, out[:60]))
                elif mode_name.startswith("mod9") and ic >= 0.145:
                    ic_anomalies.append((ic, label, out[:60]))

    # Control nulo por barajado sobre la anomalía máxima (si existe)
    print(f"[*] Extracciones generadas (tape + running-key): {len(extracted)}")
    if ic_anomalies:
        ic_anomalies.sort(reverse=True)
        top_ic, top_lbl, top_snip = ic_anomalies[0]
        print(f"[*] Top IC observado: {top_ic:.4f} en {top_lbl} ({top_snip!r})")
        # Nulo de barajado (20 permutaciones de dbbi/faed)
        rng = random.Random(42)
        null_ics = []
        base_chars = list(dbbi if "dbbi" in top_lbl else faed)
        for _ in range(20):
            rng.shuffle(base_chars)
            shuf = "".join(base_chars)
            # Evaluar IC con la misma familia si es tape o mod26
            null_ics.append(index_of_coincidence(shuf))
        print(f"    Control nulo barajado (IC crudo medio): {sum(null_ics)/len(null_ics):.4f}")
    else:
        print("[*] Sin anomalías de IC por encima de umbral (mod26 >= 0.062, mod9 >= 0.145).")

    # 3. Evaluación en el oráculo AES
    unique_strings = list(dict.fromkeys(extracted.values()))
    print(f"[*] Strings únicos a evaluar en gsmg_oracle: {len(unique_strings)}")

    hits = []
    pkcs_anomalies = 0
    total_ops = 0

    for s in unique_strings:
        pw_variants = [s.encode("utf-8", errors="ignore"), sha256_hex(s).encode("utf-8")]
        for tname in targets:
            ct_raw = candados[tname]
            for pw_b in pw_variants:
                for md in ("sha256", "md5"):
                    total_ops += 1
                    res = evaluar_candidato_aes(ct_raw, pw_b, md=md)
                    if res:
                        tipo = res.get("tipo")
                        if tipo in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                            hits.append((tname, md, s[:60], res))
                            print(f"[!!! HIT REAL !!!] {tname} ({md}) s={s[:60]!r} -> {res}")
                        else:
                            pkcs_anomalies += 1

    print(f"[*] Finalizado EXP 625. Ops AES: {total_ops} | Hits reales: {len(hits)} | Baja entropía: {pkcs_anomalies}")


if __name__ == "__main__":
    main()
