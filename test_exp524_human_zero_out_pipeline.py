#!/usr/bin/env python3
"""
Exp 524 (Mentalidad de autor humano - La tuberia exacta de agda y cfob con 'zeroed out' y primos):
En SalPhaseIon, agda (63) y cfob (29) se decodifican con 2 lineas de Python:
  dec = s.translate(maketrans('abcdefghio', '1234567890'))
  bytes.fromhex(hex(int(dec, 10))[2:])
El autor dijo en el hint de Navidad (2021-12-25):
  "We've seen prime numbers being mentioned; well, that is definitely an aspect which is
   required to proceed. Furthermore, along the way, some characters need to be 'zeroed out'.."

Este script audita dbbi (91) y faed (570) bajo ESA MISMA TUBERIA EXACTA tras aplicar todas
las reglas humanas de 'zeroed out' (reemplazar por '0' o eliminar):
1) Control positivo obligatorio: agda -> 'lastwordsbeforearchichoice', cfob -> 'thispassword'.
2) Los 512 subconjuntos posibles de {a..i} reemplazados por '0' (o eliminados).
3) Posiciones primas (0-based y 1-based), compuestas, gemelas (twin primes) y multiplos de
   primos p in {2,3,5,7,11,13,17,19,23,29,31,37,41,43} reemplazadas por '0' o eliminadas.
4) Cruce de (2) y (3): reemplazar por '0' solo cuando TANTO la posicion ES prima COMO el
   digito es primo ({b,c,e,g} = {2,3,5,7}) o no-primo.
5) Lectura decimal por bloques (usando los '0' como separadores de enteros decimal/ASCII).
"""

import binascii
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
TRANS_BASE = str.maketrans("abcdefghio", "1234567890")


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True


PRIMES_SET = {n for n in range(2, 600) if is_prime(n)}
TWIN_PRIMES_SET = {p for p in PRIMES_SET if (p - 2 in PRIMES_SET or p + 2 in PRIMES_SET)}


def dec_to_ascii_metrics(dec_str: str):
    dec_clean = dec_str.lstrip("0")
    if not dec_clean:
        return 0, 0.0, b""
    val = int(dec_clean, 10)
    hx = hex(val)[2:]
    if len(hx) % 2:
        hx = "0" + hx
    bs = bytes.fromhex(hx)
    if not bs:
        return 0, 0.0, b""
    # Calcular racha imprimible y ratio alfanumerico lowercase
    best_run = cur_run = 0
    alnum = 0
    for b in bs:
        if 32 <= b < 127:
            cur_run += 1
            best_run = max(best_run, cur_run)
        else:
            cur_run = 0
        if (97 <= b <= 122) or (48 <= b <= 57) or b == 32:
            alnum += 1
    return best_run, alnum / len(bs), bs


def run_positive_controls(agda: str, cfob: str):
    r_agda, ratio_a, bs_a = dec_to_ascii_metrics(agda.translate(TRANS_BASE))
    r_cfob, ratio_c, bs_c = dec_to_ascii_metrics(cfob.translate(TRANS_BASE))
    assert bs_a == b"lastwordsbeforearchichoice", f"Fallo agda: {bs_a}"
    assert bs_c == b"thispassword", f"Fallo cfob: {bs_c}"
    print(f"[OK] Controles positivos SalPhaseIon: agda={bs_a.decode()} (run={r_agda}), cfob={bs_c.decode()} (run={r_cfob})")


def audit_target(name: str, s: str):
    print(f"\n==================== AUDITORIA: {name} (len={len(s)}) ====================")
    base_dec = s.translate(TRANS_BASE)
    candidates = []

    # 1. Los 512 subconjuntos de {1..9} reemplazados por '0' o eliminados
    digits = "123456789"
    for mask in range(1, 511):
        zero_set = {digits[i] for i in range(9) if (mask >> i) & 1}
        tag = "".join(sorted(zero_set))
        # Reemplazar por '0'
        d_zero = "".join("0" if c in zero_set else c for c in base_dec)
        candidates.append((f"subset_zero({tag})", d_zero))
        # Eliminar
        d_del = "".join(c for c in base_dec if c not in zero_set)
        if len(d_del) >= 12:
            candidates.append((f"subset_del({tag})", d_del))

    # 2. Reglas de posiciones primas (0-based y 1-based, normal y reverso)
    for dir_name, seq in [("fwd", base_dec), ("rev", base_dec[::-1])]:
        n = len(seq)
        rules = [
            ("prime_0b", lambda i, c: i in PRIMES_SET),
            ("prime_1b", lambda i, c: (i + 1) in PRIMES_SET),
            ("nonprime_0b", lambda i, c: i not in PRIMES_SET),
            ("nonprime_1b", lambda i, c: (i + 1) not in PRIMES_SET),
            ("twinprime_0b", lambda i, c: i in TWIN_PRIMES_SET),
            ("twinprime_1b", lambda i, c: (i + 1) in TWIN_PRIMES_SET),
            ("prime_idx_AND_prime_dig_0b", lambda i, c: (i in PRIMES_SET) and (c in "2357")),
            ("prime_idx_AND_prime_dig_1b", lambda i, c: ((i + 1) in PRIMES_SET) and (c in "2357")),
            ("prime_idx_AND_comp_dig_0b", lambda i, c: (i in PRIMES_SET) and (c not in "2357")),
            ("prime_idx_AND_comp_dig_1b", lambda i, c: ((i + 1) in PRIMES_SET) and (c not in "2357")),
        ]
        for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43]:
            rules.append((f"mult_{p}_0b", lambda i, c, p=p: i > 0 and i % p == 0))
            rules.append((f"mult_{p}_1b", lambda i, c, p=p: (i + 1) % p == 0))

        for rname, fn in rules:
            d_z = "".join("0" if fn(i, seq[i]) else seq[i] for i in range(n))
            candidates.append((f"{dir_name}_{rname}_zero", d_z))
            d_d = "".join(seq[i] for i in range(n) if not fn(i, seq[i]))
            if len(d_d) >= 12:
                candidates.append((f"{dir_name}_{rname}_del", d_d))

    # Evaluar todos los candidatos por racha imprimible y ratio alfanumerico
    results = []
    for label, dec_s in candidates:
        run, ratio, bs = dec_to_ascii_metrics(dec_s)
        if len(bs) >= 5:
            results.append((run, ratio, label, bs))

    results.sort(key=lambda x: (x[0], x[1]), reverse=True)
    print(f"Total transformaciones evaluadas en {name}: {len(candidates)}")
    print("Top 8 por racha ASCII imprimible:")
    for run, ratio, label, bs in results[:8]:
        print(f"  [{label:34s}] run={run:2d}/{len(bs):3d} (alnum={ratio:.2f}) -> {repr(bs[:65])}")

    results_ratio = [r for r in results if len(r[3]) >= 8]
    results_ratio.sort(key=lambda x: (x[1], x[0]), reverse=True)
    print("Top 5 por ratio a-z0-9 (len>=8):")
    for run, ratio, label, bs in results_ratio[:5]:
        print(f"  [{label:34s}] alnum={ratio:.2f} (run={run:2d}/{len(bs):3d}) -> {repr(bs[:65])}")


def main():
    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, _, _ = raw.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]

    run_positive_controls(agda, cfob)
    audit_target("dbbi", dbbi)
    audit_target("faed", faed)


if __name__ == "__main__":
    main()
