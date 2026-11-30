#!/usr/bin/env python3
"""
Exp 520 (Frente 3 - Via 1: Dualidad yinyang como operador criptografico):
1) Diagnostico estructural de operaciones duales entre:
   - salph_inner (96B) vs ct_p32_trailing (96B)
   - salph_part1 (48B: U2FsdGVkX186...) vs salph_part2 (48B: QvX0t8v3...)
   Operadores: XOR, XOR reverso, ~XOR, bit-reversal, ~bit-reversal (formato 2023),
   suma/resta mod 256. Verifica entropia, 'Salted__', rachas ASCII >= 12 y secp256k1.
2) Evaluacion en Oraculo AES (con control positivo) de variantes duales de los blobs
   (salts intercambiados, 48B solo, XOR de ciphertexts, ~bitrev de ciphertexts)
   frente a todas las claves conocidas del puzzle y sus transformaciones duales yinyang.
"""

import base64
import hashlib
import math
import sys
import time
from collections import Counter
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def bit_reverse_bytes(data: bytes) -> bytes:
    return bytes(int(f"{b:08b}"[::-1], 2) for b in data)


def bit_not_bytes(data: bytes) -> bytes:
    return bytes(b ^ 0xFF for b in data)


def xor_bytes(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def shannon_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    c = Counter(data)
    n = len(data)
    return -sum((cnt / n) * math.log2(cnt / n) for cnt in c.values())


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


def inspect_buffer(label: str, buf: bytes):
    ent = shannon_entropy(buf)
    run = gsmg_oracle.racha_imprimible(buf)
    has_salted = b"Salted__" in buf
    secp_hits = []
    for i in range(max(0, len(buf) - 31)):
        ok, w = gsmg_oracle.check_secp256k1_privkey(buf[i : i + 32])
        if ok:
            secp_hits.append((i, w))
    if ent < 6.0 or run >= 10 or has_salted or secp_hits:
        print(f"  [SIGNAL] {label}: len={len(buf)}, ent={ent:.3f}, max_ascii_run={run}, salted={has_salted}, secp={secp_hits}")
    return ent, run


def main():
    t0 = time.time()
    run_positive_controls()

    salph = load_ct("ct_salphaseion.txt")       # 96B
    p32 = load_ct("ct_p32_trailing.txt")        # 96B
    cosmic = load_ct("ct_cosmic.txt")           # 1344B

    salph_p1 = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z")  # 48B
    salph_p2 = base64.b64decode("QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")  # 48B

    salt_s, ct_s = salph[8:16], salph[16:]
    salt_p, ct_p = p32[8:16], p32[16:]

    # 1. Diagnostico estructural de operadores duales
    print("=== PARTE 1: DIAGNOSTICO DUAL DE BLOBS ===")
    pairs = [
        ("ct_salph ^ ct_p32", xor_bytes(ct_s, ct_p)),
        ("ct_salph ^ rev(ct_p32)", xor_bytes(ct_s, ct_p[::-1])),
        ("ct_salph ^ ~ct_p32", xor_bytes(ct_s, bit_not_bytes(ct_p))),
        ("ct_salph ^ bitrev(ct_p32)", xor_bytes(ct_s, bit_reverse_bytes(ct_p))),
        ("ct_salph ^ ~bitrev(ct_p32)", xor_bytes(ct_s, bit_not_bytes(bit_reverse_bytes(ct_p)))),
        ("ct_salph - ct_p32 mod256", bytes((a - b) % 256 for a, b in zip(ct_s, ct_p))),
        ("ct_salph + ct_p32 mod256", bytes((a + b) % 256 for a, b in zip(ct_s, ct_p))),
        ("salph_p1 ^ salph_p2 (48B)", xor_bytes(salph_p1, salph_p2)),
        ("salph_p1[16:] ^ salph_p2[16:] (32B)", xor_bytes(salph_p1[16:], salph_p2[16:])),
        ("salph_p1[16:] ^ salph_p2[:32] (32B)", xor_bytes(salph_p1[16:], salph_p2[:32])),
        ("~bitrev(ct_salph)", bit_not_bytes(bit_reverse_bytes(ct_s))),
        ("~bitrev(ct_p32)", bit_not_bytes(bit_reverse_bytes(ct_p))),
    ]
    max_run_obs = 0
    min_ent_obs = 9.0
    for lbl, buf in pairs:
        ent, run = inspect_buffer(lbl, buf)
        max_run_obs = max(max_run_obs, run)
        min_ent_obs = min(min_ent_obs, ent)
    print(f"Diagnostico dual ({len(pairs)} ops): min_ent={min_ent_obs:.3f}, max_ascii_run={max_run_obs}")

    # 2. Claves base y sus transformaciones duales yinyang
    base_tokens = [
        "causality",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "thematrixhasyou",
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "theoneandonly",
        "ciaobellao",
        "yellowblueprimes",
        "yinyang",
        "yingyang",
        "cosmicduality",
        "salphaseion",
        "enter",
        "shabefanstoo",
        "6108766549978798108108736759668",
        "479484",
        "a795de117e472590e572dc193130c763e3fb555ee5db9d34494e156152e50735",
    ]
    # Agregar combinaciones de la receta
    base_tokens += [
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        "yellowblueprimes matrixsumlist lastwordsbeforearchichoice yinyang",
        "thispasswordourfirsthintisyourlastcommand",
        "ourfirsthintisyourlastcommandenter",
        "lastwordsbeforearchichoicethispasswordourfirsthintisyourlastcommand",
        "4794846108766549978798108108736759668ciaobellaoyinyang",
    ]

    key_cands = set()
    for t in base_tokens:
        b = t.encode("utf-8")
        h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
        h_dig = hashlib.sha256(b).digest()
        for src in (b, h_hex, h_dig):
            key_cands.add(src)
            key_cands.add(src[::-1])
            key_cands.add(bit_not_bytes(src))
            key_cands.add(bit_reverse_bytes(src))
            key_cands.add(bit_not_bytes(bit_reverse_bytes(src)))
            key_cands.add(bit_reverse_bytes(bit_not_bytes(src)))
            # SHA256 de la version dual
            for dual in (bit_not_bytes(src), bit_reverse_bytes(src), bit_not_bytes(bit_reverse_bytes(src)), src[::-1]):
                key_cands.add(hashlib.sha256(dual).hexdigest().encode("ascii"))
                key_cands.add(hashlib.sha256(dual).digest())

    # 3. Variantes duales de los blobs AES
    salt_xor = xor_bytes(salt_s, salt_p)
    ct_xor = xor_bytes(ct_s, ct_p)
    blob_variants = [
        ("salph_inner", salph),
        ("p32_trailing", p32),
        ("cosmic", cosmic),
        ("salph_part1_48B", salph_p1),
        ("salph_with_p32_salt", b"Salted__" + salt_p + ct_s),
        ("p32_with_salph_salt", b"Salted__" + salt_s + ct_p),
        ("ct_xor_salt_s", b"Salted__" + salt_s + ct_xor),
        ("ct_xor_salt_p", b"Salted__" + salt_p + ct_xor),
        ("ct_xor_salt_xor", b"Salted__" + salt_xor + ct_xor),
        ("salph_bitrev_ct", b"Salted__" + salt_s + bit_reverse_bytes(ct_s)),
        ("salph_not_bitrev_ct", b"Salted__" + salt_s + bit_not_bytes(bit_reverse_bytes(ct_s))),
        ("p32_bitrev_ct", b"Salted__" + salt_p + bit_reverse_bytes(ct_p)),
        ("p32_not_bitrev_ct", b"Salted__" + salt_p + bit_not_bytes(bit_reverse_bytes(ct_p))),
    ]

    print(f"Claves duales unicas: {len(key_cands)} | Variantes de blob: {len(blob_variants)}")
    evals = 0
    hits = []
    for kw in sorted(key_cands):
        for bname, b_raw in blob_variants:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(b_raw, kw, md=md)
                if res:
                    hits.append((bname, md, kw[:40], res))
                    print(f"[HIT] {bname} ({md}) kw={kw[:40]} -> {res}")

    elapsed = time.time() - t0
    print("=== RESULTADOS EXP 520 (VIA 1: DUALIDAD YINYANG COMO OPERADOR CRIPTOGRAFICO) ===")
    print(f"Evaluaciones AES totales: {evals}")
    print(f"Hits reales: {len(hits)}")
    print(f"Tiempo: {elapsed:.2f}s")


if __name__ == "__main__":
    main()
