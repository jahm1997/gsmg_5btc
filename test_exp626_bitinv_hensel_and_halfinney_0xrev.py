#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 626:
1) Prueba 1: Bytes con bits invertidos estilo #8446 (~b & 0xFF, bit_reverse_8, ambos)
   en dbbi (91) y faed (570) directo (base 9 y base 10) + 2-adic Hensel con inserción de '0's.
   Incluye control positivo con CFOB ('thispassword') sin sus 'o's.
2) Prueba 2: Regla 0x invertida de Fase 3 ("0x" + s[::-1].encode().hex()) y variantes
   aplicadas a respuestas de fases + hitos de Hal Finney / Fran Finney / Bloque 170 / RPOW / Laszlo.
"""
import os
import sys
import json
import base64
import hashlib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from gsmg_oracle import cargar_4_candados, evaluar_candidato_aes, racha_imprimible


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def bit_rev8(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


TRANSFORMS = {
    "id": lambda b: b,
    "inv": lambda b: (~b) & 0xFF,
    "rev": bit_rev8,
    "inv_rev": lambda b: bit_rev8((~b) & 0xFF),
}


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


def test_direct_bitinv_on_blocks(dbbi: str, faed: str) -> list[str]:
    print("[*] Prueba 1A: Conversión directa (base 9 y base 10) + transformaciones de bits #8446...")
    found_strings = []
    for name, s in [("dbbi", dbbi), ("dbbi_rev", dbbi[::-1]), ("faed", faed), ("faed_rev", faed[::-1])]:
        d9 = "".join(str(ord(c) - ord("a")) for c in s)
        d10 = "".join(str(ord(c) - ord("a") + 1) for c in s)
        for base_name, digits, base in [("b9_0_8", d9, 9), ("b10_1_9", d10, 10)]:
            val = int(digits, base)
            blen = (val.bit_length() + 7) // 8
            raw_be = val.to_bytes(blen, "big")
            raw_le = val.to_bytes(blen, "little")
            for end_name, raw in [("BE", raw_be), ("LE", raw_le)]:
                for tname, fn in TRANSFORMS.items():
                    if tname == "id":
                        continue
                    tbytes = bytes(fn(b) for b in raw)
                    racha = racha_imprimible(tbytes)
                    if racha >= 12:
                        snip = tbytes.decode("latin1")
                        print(f"  [!] Racha={racha} en {name} {base_name} {end_name} {tname}: {snip[:80]!r}")
                        found_strings.append(snip)
    if not found_strings:
        print("  [-] Ninguna racha >= 12 en conversión directa con bits invertidos.")
    return found_strings


ALLOWED_ASCII_COMPACT = set(range(0x61, 0x7B)) | set(range(0x30, 0x3A)) | {0x20, 0x5F}


def hensel_2adic_zero_insert(digits_1_9: str, transform_fn, max_zeros_per_step: int = 2, beam_width: int = 10000, allowed=ALLOWED_ASCII_COMPACT):
    """
    Reconstruye sufijos decimales insertando '0's entre dígitos de digits_1_9 (de derecha a izquierda)
    exigiendo que cada byte (8 bits) transformado caiga en el conjunto permitido (por defecto [a-z0-9_ ]).
    """
    rev_d = digits_1_9[::-1]
    n = len(rev_d)
    states = [(0, 0, 0, b"")]
    solutions = []

    while states:
        next_states = []
        for pos, val, dlen, b_acc in states:
            if pos == n:
                rem = val >> (8 * len(b_acc))
                ok = True
                extra = b""
                while rem > 0:
                    tb = transform_fn(rem & 0xFF)
                    if tb not in allowed:
                        ok = False
                        break
                    extra += bytes([tb])
                    rem >>= 8
                if ok and (b_acc + extra):
                    solutions.append((b_acc + extra)[::-1])
                continue

            digit = int(rev_d[pos])
            for z in range(max_zeros_per_step + 1):
                new_dlen = dlen + z + 1
                new_val = val + digit * (10 ** (dlen + z))
                new_b = b_acc
                ok = True
                while new_dlen >= 8 * (len(new_b) + 1):
                    byte_val = (new_val >> (8 * len(new_b))) & 0xFF
                    t_val = transform_fn(byte_val)
                    if t_val not in allowed:
                        ok = False
                        break
                    new_b += bytes([t_val])
                if ok:
                    next_states.append((pos + 1, new_val, new_dlen, new_b))

        if not next_states:
            break
        next_states.sort(key=lambda x: (x[2], -len(x[3])))
        states = next_states[:beam_width]
        if len(solutions) >= 5:
            break

    return solutions


def test_hensel_zero_insertion(dbbi: str) -> None:
    print("[*] Prueba 1B: Control positivo Hensel 2-ádico en CFOB sin 'o's + barrido en dbbi...")
    cfob_dec = str(int.from_bytes(b"thispassword", "big"))
    cfob_no_zero = cfob_dec.replace("0", "")
    ctrl_sols = hensel_2adic_zero_insert(cfob_no_zero, TRANSFORMS["id"], max_zeros_per_step=2, beam_width=10000)
    ctrl_ok = any(b"thispassword" in s for s in ctrl_sols)
    print(f"  [{'OK' if ctrl_ok else 'FALLO'}] Control positivo Hensel CFOB sin ceros: {ctrl_sols[:2]}")

    dbbi_dec = "".join(str(ord(c) - ord("a") + 1) for c in dbbi)
    for tname in ("inv", "rev", "inv_rev"):
        sols = hensel_2adic_zero_insert(dbbi_dec, TRANSFORMS[tname], max_zeros_per_step=2, beam_width=10000)
        print(f"  [-] Hensel dbbi ({tname}): {len(sols)} soluciones -> {sols[:2]}")


def build_pioneer_0x_candidates() -> list[str]:
    phase_texts = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "ciaobellao",
        "HASHTHETEXT",
        "yinyang",
        "yingyang",
    ]
    pioneer_texts = [
        "Running bitcoin",
        "running bitcoin",
        "runningbitcoin",
        "Hal Finney",
        "halfinney",
        "Harold Thomas Finney II",
        "Fran Finney",
        "franfinney",
        "hal and fran",
        "halandfran",
        "half and better half",
        "halfandbetterhalf",
        "RPOW",
        "Reusable Proofs of Work",
        "170",
        "f4184fc596403b9d638783cf57adfe4c75c605f6356fbc91338530e9831e9e16",
        "1Q2TWHE3GMdB6BZKafqwxXtWAWgFt5Jvm3",
        "Alcor",
        "A-2739",
        "Laszlo Hanyecz",
        "2010-05-22",
        "10000",
        "a1075db55d416d3ca199f55b6084e2115b9345e16c5cf302fc80e9d5fbf5d48d",
        "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    ]

    all_base = phase_texts + pioneer_texts
    cands: list[str] = []
    seen: set[str] = set()

    def add(x: str) -> None:
        if x not in seen:
            seen.add(x)
            cands.append(x)

    for s in all_base:
        rev_s = s[::-1]
        hex_up = rev_s.encode("utf-8").hex().upper()
        hex_lo = hex_up.lower()
        for v in (
            s,
            rev_s,
            "0x" + hex_up,
            "0x" + hex_lo,
            hex_up,
            hex_lo,
            "0x" + s.encode("utf-8").hex().upper(),
            "0x" + s.encode("utf-8").hex().lower(),
        ):
            add(v)

        # Cápsula shabef(first_hint) + sep + shabef(v)
        first_hints = [
            "theseedisplanted",
            "theflowerblossomsthroughwhatseemstobeaconcretesurface",
            sha256_hex("theflowerblossomsthroughwhatseemstobeaconcretesurface"),
            "HASHTHETEXT",
        ]
        hv = sha256_hex(v)
        for fh in first_hints:
            hfh = sha256_hex(fh)
            for sep in ("", "\n", "enter"):
                add(f"{hfh}{sep}{hv}")
                add(sha256_hex(f"{hfh}{sep}{hv}"))

    return cands


def main() -> None:
    print("[*] Verificando controles positivos...")
    run_positive_controls()

    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi, faed = bloques["dbbi"], bloques["faed"]

    direct_hits = test_direct_bitinv_on_blocks(dbbi, faed)
    test_hensel_zero_insertion(dbbi)

    cands = build_pioneer_0x_candidates() + direct_hits
    candados = cargar_4_candados(BASE_DIR)
    targets = ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]

    print(f"[*] Prueba 2: Evaluando {len(cands)} candidatos (regla 0x invertida + Hal Finney/Bitcoin) en {targets}...")
    hits = []
    total_ops = 0
    for c in cands:
        for pw_b in (c.encode("utf-8"), sha256_hex(c).encode("utf-8")):
            for tname in targets:
                for md in ("sha256", "md5"):
                    total_ops += 1
                    res = evaluar_candidato_aes(candados[tname], pw_b, md=md)
                    if res and res.get("tipo") in ("SECP256K1_HIT", "ASCII_TEXT", "EBCDIC_CP037_TEXT", "EBCDIC_CP500_TEXT"):
                        hits.append((tname, md, c[:60], res))
                        print(f"[!!! HIT REAL !!!] {tname} ({md}) cand={c[:60]!r} -> {res}")

    print(f"[*] Finalizado EXP 626. Ops AES: {total_ops} | Hits reales: {len(hits)}")


if __name__ == "__main__":
    main()
