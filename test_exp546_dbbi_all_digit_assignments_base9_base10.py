"""
Exp 546 - FOCO 100% dbbi: cierre EXHAUSTIVO de la tuberia del autor (numero -> hex -> ASCII)
bajo TODA asignacion letra->digito (no solo a=1..i=9).

Tuberia verificada del autor (agda, cfob): letras -> digitos -> int base 10 -> hex -> ASCII.
Huecos que cierra:
  - Base 10: las 9 letras de dbbi a 9 digitos distintos de 0..9  -> 10*9! = 3.628.800 asignaciones
  - Base 9 : las 9 letras a los digitos 0..8 (permutacion)         -> 9!   =   362.880 asignaciones
  - En ambos sentidos de lectura (directo y reverso).
Truco de velocidad: int(s) es lineal en los digitos -> v = sum(d_letra * W_letra),
con W_letra = sum(base^(n-1-pos)) precalculado.
Control positivo: frase ASCII codificada con una asignacion aleatoria se recupera.
"""

import itertools
import random
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LETTERS = "abcdefghi"
PRINTABLE = bytes(range(32, 127))


def weights(s: str, base: int) -> list:
    n = len(s)
    w = {ch: 0 for ch in LETTERS}
    for pos, ch in enumerate(s):
        w[ch] += base ** (n - 1 - pos)
    return [w[ch] for ch in LETTERS]


def score_bytes(v: int):
    if v <= 0:
        return 0.0, 0.0, b""
    b = v.to_bytes((v.bit_length() + 7) // 8, "big")
    nonprint = len(b.translate(None, PRINTABLE))
    pr = 1.0 - nonprint / len(b)
    if pr < 0.80:
        return pr, 0.0, b
    low = sum(1 for x in b if 97 <= x <= 122) / len(b)
    return pr, low, b


def sweep(s: str, base: int, digit_pool, label: str, top: list, keep: int = 8):
    W = weights(s, base)
    W64 = [w & 0xFFFFFFFFFFFFFFFF for w in W]
    w0, w1, w2, w3, w4, w5, w6, w7, w8 = W64
    checked = 0
    for perm in itertools.permutations(digit_pool, 9):
        checked += 1
        p0, p1, p2, p3, p4, p5, p6, p7, p8 = perm
        t64 = (p0 * w0 + p1 * w1 + p2 * w2 + p3 * w3 + p4 * w4
               + p5 * w5 + p6 * w6 + p7 * w7 + p8 * w8) & 0xFFFFFFFFFFFFFFFF
        if not (32 <= (t64 & 0xFF) <= 126):
            continue
        if not (32 <= ((t64 >> 8) & 0xFF) <= 126):
            continue
        if not (32 <= ((t64 >> 16) & 0xFF) <= 126 and 32 <= ((t64 >> 24) & 0xFF) <= 126):
            continue
        if not (32 <= ((t64 >> 32) & 0xFF) <= 126 and 32 <= ((t64 >> 40) & 0xFF) <= 126):
            continue
        v = (p0 * W[0] + p1 * W[1] + p2 * W[2] + p3 * W[3] + p4 * W[4]
             + p5 * W[5] + p6 * W[6] + p7 * W[7] + p8 * W[8])
        pr, low, b = score_bytes(v)
        if pr >= 0.80:
            top.append((pr + low, pr, low, label, "".join(map(str, perm)), b))
    return checked


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, _, _ = raw.split("z")
    dbbi = p0[:91]
    assert len(dbbi) == 91 and set(dbbi) <= set(LETTERS)

    # Control positivo 1: la tuberia real del autor reproduce cfob -> thispassword
    v_cfob = int(cfob.translate(str.maketrans("abcdefghio", "1234567890")))
    assert v_cfob.to_bytes((v_cfob.bit_length() + 7) // 8, "big") == b"thispassword"

    # Control positivo 2: frase de 37 bytes codificada con asignacion ALEATORIA (base 10, 9 de 10 digitos)
    rng = random.Random(91)
    # Use a 25-byte phrase (25 bytes -> ~60 decimal digits) where 9 distinct digits occur naturally
    tries = 0
    while True:
        tries += 1
        pt = b"secret key in dbbi!" + bytes(rng.choice(b"abcdefghijklmnop") for _ in range(6))
        dec = str(int.from_bytes(pt, "big"))
        if len(set(dec)) == 9:
            break
    letters = list(LETTERS)
    rng.shuffle(letters)
    syn10 = "".join(dict(zip(sorted(set(dec)), letters))[c] for c in dec)
    top_c = []
    sweep(syn10, 10, range(10), "CTRL10", top_c)
    assert any(b == pt for *_, b in top_c), "Fallo control base 10"

    pt9 = b"the secret key is hidden in dbbi now!"
    v9 = int.from_bytes(pt9, "big")
    d9 = []
    while v9:
        d9.append(v9 % 9)
        v9 //= 9
    rng.shuffle(letters)
    syn9 = "".join(letters[d] for d in reversed(d9))
    top_c9 = []
    sweep(syn9, 9, range(9), "CTRL9", top_c9)
    assert any(b == pt9 for *_, b in top_c9), "Fallo control base 9"
    print(f"[OK] Controles positivos: cfob->'thispassword'; frase sintetica base10 (hallada tras {tries} intentos, {len(dec)} cifras con 9 digitos) y base9 recuperadas con asignacion aleatoria")

    top = []
    n10 = sweep(dbbi, 10, range(10), "B10_directo", top)
    n10r = sweep(dbbi[::-1], 10, range(10), "B10_reverso", top)
    n9 = sweep(dbbi, 9, range(9), "B9_directo", top)
    n9r = sweep(dbbi[::-1], 9, range(9), "B9_reverso", top)

    total = n10 + n10r + n9 + n9r
    top.sort(key=lambda x: x[0], reverse=True)
    print(f"\nAsignaciones evaluadas: base10={n10}+{n10r}, base9={n9}+{n9r}, total={total}")
    print(f"Salidas con >=80% imprimible: {len(top)}")
    for _, pr, low, label, perm, b in top[:12]:
        txt = "".join(chr(x) if 32 <= x <= 126 else "." for x in b)
        print(f"  pr={pr:.2f} low={low:.2f} | {label:11s} | a..i={perm} -> '{txt[:60]}'")

    print(f"\nTiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
