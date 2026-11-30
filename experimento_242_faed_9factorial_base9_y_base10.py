#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 242: BARRIDO 9! DE faed (el hueco que deja el Exp 238)
==================================================================
Por qué existe este archivo:
  El Exp 238 (`experimento_238_bigint_base9_exhaustivo.py`) ya hace el barrido
  exhaustivo de las 362.880 permutaciones de a..i -> digitos, pero su Vector 1
  solo las aplica a `dbbi` (91 chars). `faed` (570 chars) nunca pasó por ese
  barrido. Este script REUTILIZA su método (pesos posicionales precomputados,
  N = sum(digito(c) * W_c)) y lo aplica a `faed`.

  No modifica ningún archivo existente. Lee `bloques_salphaseion.json`, que es
  la fuente autoritativa: verificada idéntica al walkthrough público
  (`gsmg_repo/README.md`) y a la página en vivo de gsmg.io.

Método del autor que se está probando (demostrado en agda y cfob):
  letras -> digitos -> leer como entero -> pasar a base 16 -> decodificar ASCII
  La incógnita es el mapeo letra->digito, que en agda/cfob es alfabetico
  (abcdefghio -> 1234567890) pero en faed podria ser cualquiera.

Oráculos (ninguno hecho a medida del resultado, fijados antes de correr):
  O1: ratio de ASCII imprimible >= 0.95   (agda y cfob dan 1.00)
  O2: ratio de [a-z ] >= 0.80             (texto ingles en minusculas)
  O3: la cadena contiene una palabra de >= 5 letras del vocabulario del puzzle
"""

import json
import os
import itertools
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LETTERS = "abcdefghi"

# Vocabulario del puzzle SOLO para el oraculo O3 (nunca se inyecta en un modelo
# de lenguaje: eso es exactamente el bug que fabrico el falso "POINT TO YIN").
VOCAB = [
    "password", "salvation", "salphaseion", "cosmic", "duality", "yinyang",
    "yellow", "blue", "prime", "rabbit", "enter", "matrix", "genesis",
    "bitcoin", "private", "better", "half", "command", "answer", "hint",
]


def load_blocks():
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), encoding="utf-8") as f:
        return json.load(f)


def positional_weights(s, base):
    """W[c] = suma de base^(L-1-k) para cada posicion k donde aparece c.

    Con esto, N = sum(digito(c) * W[c]) para cualquier mapeo, y el bigint
    pesado se calcula una sola vez en lugar de 362.880 veces.
    """
    L = len(s)
    w = {c: 0 for c in LETTERS}
    p = 1
    for k in range(L - 1, -1, -1):
        w[s[k]] += p
        p *= base
    return w


def to_bytes(n):
    if n <= 0:
        return b""
    h = format(n, "x")
    if len(h) % 2:
        h = "0" + h
    return bytes.fromhex(h)


def oracles(b):
    """Devuelve (nombre_oraculo, detalle) si pasa alguno; None si no."""
    if not b:
        return None
    n = len(b)
    printable = sum(1 for x in b if 32 <= x < 127)
    if printable / n >= 0.95:
        return ("O1_imprimible", f"{printable}/{n}")
    lower = sum(1 for x in b if x == 32 or 97 <= x <= 122)
    if lower / n >= 0.80:
        return ("O2_minusculas", f"{lower}/{n}")
    try:
        txt = b.decode("latin-1").lower()
    except Exception:
        return None
    for word in VOCAB:
        if word in txt:
            return ("O3_vocabulario", word)
    return None


def sweep(name, s, base, digit_pool):
    """Barre todas las asignaciones de 9 digitos distintos de digit_pool a a..i."""
    w = positional_weights(s, base)
    wl = [w[c] for c in LETTERS]
    t0 = time.time()
    tested = 0
    hits = []
    best = (0.0, None, None)  # (ratio imprimible, perm, bytes)

    for perm in itertools.permutations(digit_pool, 9):
        if perm[0] == 0 and s[0] == LETTERS[perm.index(0)] if False else False:
            pass
        n = 0
        for d, weight in zip(perm, wl):
            if d:
                n += d * weight
        tested += 1
        b = to_bytes(n)
        if not b:
            continue
        pr = sum(1 for x in b if 32 <= x < 127) / len(b)
        if pr > best[0]:
            best = (pr, perm, b)
        r = oracles(b)
        if r:
            hits.append((perm, r, b[:120]))
            print(f"  *** {name} base{base} perm={''.join(map(str, perm))} "
                  f"{r[0]}={r[1]} -> {b[:100]!r}")

    dt = time.time() - t0
    print(f"  {name} base{base}: {tested:,} mapeos en {dt:.1f}s "
          f"({tested / max(dt, 1e-9):,.0f}/s) | hits: {len(hits)}")
    print(f"     mejor ratio imprimible: {best[0]:.3f} "
          f"(perm {''.join(map(str, best[1])) if best[1] else '-'}) "
          f"-> {best[2][:70]!r}" if best[1] else "")
    return hits


def control(blocks):
    """Linea base: el metodo del autor sobre agda y cfob debe dar 1.00."""
    print("=" * 70)
    print("CONTROL: el metodo probado sobre agda y cfob (debe dar ratio 1.00)")
    print("=" * 70)
    table = str.maketrans("abcdefghio", "1234567890")
    for label, s in [
        ("agda", "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"),
        ("cfob", "cfobfdhgdobdgooiigdocdaoofidh"),
    ]:
        b = to_bytes(int(s.translate(table)))
        pr = sum(1 for x in b if 32 <= x < 127) / len(b)
        print(f"  {label}: {len(b)} bytes, imprimible {pr:.2f} -> {b!r}")
        assert pr == 1.0, f"el control {label} fallo: el metodo no se reprodujo"
    print("  controles OK: el oraculo O1 (>=0.95) detectaria un acierto real.\n")


def main():
    blocks = load_blocks()
    faed = blocks["faed"]
    dbbi = blocks["dbbi"]

    # La fuente autoritativa, verificada contra el walkthrough publico y la
    # pagina en vivo. Si estos asserts fallan, el json cambio y hay que revisar.
    assert len(faed) == 570, f"faed mide {len(faed)}, se esperaban 570"
    assert len(dbbi) == 91, f"dbbi mide {len(dbbi)}, se esperaban 91"
    assert set(faed) == set(LETTERS), f"alfabeto de faed inesperado: {sorted(set(faed))}"

    control(blocks)

    print("=" * 70)
    print("VECTOR 1: faed, 9! mapeos a los digitos 1..9 (base 9 y base 10)")
    print("=" * 70)
    total = []
    for base in (9, 10):
        total += sweep("faed", faed, base, list(range(1, 10)))

    print()
    print("=" * 70)
    print("VECTOR 2: faed, 10P9 mapeos incluyendo el digito 0 (como agda/cfob)")
    print("=" * 70)
    for base in (10,):
        total += sweep("faed", faed, base, list(range(10)))

    print()
    print("=" * 70)
    print(f"RESULTADO: {len(total)} candidatos que pasan algun oraculo")
    print("=" * 70)
    if not total:
        print("Ninguno. El metodo del autor no abre faed bajo ningun mapeo de digitos.")


if __name__ == "__main__":
    main()
