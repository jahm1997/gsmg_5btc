#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 475 — Hipotesis "zeroed out" (C6) en faed (570) y dbbi (91)
1. Reemplazar cada letra X in 'a'..'i' (en especial 'g'=107) por '0' (y tambien probar eliminarla),
   y convertir el resultado como BigInt Base-10 / Base-9 -> bytes (directo y reverso).
2. Inspeccionar racha ASCII, EBCDIC, 'Salted__', 'yinyang', y claves secp256k1.
3. Probar tambien las cadenas resultantes y sus SHA256 contra los 3 oraculos AES reales.
"""

import base64
import hashlib
import json
import os
import time
from gsmg_oracle import check_secp256k1_privkey, evaluar_candidato_aes, racha_imprimible

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

DBBI = bloques["dbbi"]
FAED = bloques["faed"]

BLOBS = {}
for name, fname in [
    ("salph", "ct_salphaseion.txt"),
    ("p32", "ct_p32_trailing.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    with open(os.path.join(BASE_DIR, fname), "rb") as f:
        raw = f.read().strip()
        if not raw.startswith(b"Salted__"):
            raw = base64.b64decode(raw)
        BLOBS[name] = raw


def main():
    t0 = time.time()
    aes_cands: set[bytes] = set()
    notable = []

    def inspect(label: str, b: bytes):
        aes_cands.add(b)
        aes_cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))
        r_asc = racha_imprimible(b)
        has_salted = b"Salted__" in b
        secp = []
        if len(b) >= 32:
            for off in range(len(b) - 31):
                ok, w = check_secp256k1_privkey(b[off : off + 32])
                if ok:
                    secp.append((off, w))
        if r_asc >= 10 or has_salted or secp:
            notable.append((label, r_asc, has_salted, secp, b[:80]))

    for bname, seq in (("faed", FAED), ("dbbi", DBBI)):
        for x in "abcdefghi":
            # Modo 1: X -> '0' (manteniendo el resto 1..9)
            s_zero = "".join("0" if c == x else str(ord(c) - 96) for c in seq)
            # Modo 2: eliminar X ("zeroed out") y mapear resto 1..9
            s_del = "".join(str(ord(c) - 96) for c in seq if c != x)
            # Modo 3: eliminar X y mapear los 8 restantes a 0..7 (octal) o 1..8
            rem_alpha = [c for c in "abcdefghi" if c != x]
            map_07 = {c: str(idx) for idx, c in enumerate(rem_alpha)}
            s_del_07 = "".join(map_07[c] for c in seq if c != x)

            for mname, num_s, bases in (
                (f"{bname}_{x}->0", s_zero, (10,)),
                (f"{bname}_del_{x}_19", s_del, (10,)),
                (f"{bname}_del_{x}_07", s_del_07, (8, 9, 10)),
            ):
                aes_cands.add(num_s.encode("ascii"))
                aes_cands.add(hashlib.sha256(num_s.encode("ascii")).hexdigest().encode("ascii"))
                for base in bases:
                    for rev_tag, ns in (("", num_s), ("_rev", num_s[::-1])):
                        if not ns:
                            continue
                        val = int(ns, base)
                        raw = val.to_bytes(max(1, (val.bit_length() + 7) // 8), "big")
                        inspect(f"{mname}_b{base}{rev_tag}", raw)
                        inspect(f"{mname}_b{base}{rev_tag}_le", raw[::-1])

    print(f"[EXP 475] Hallazgos estructurales (racha>=10, Salted__, secp256k1): {len(notable)}")
    for lbl, r_asc, sal, secp, prev in notable:
        print(f"  -> {lbl} racha={r_asc} salted={sal} secp={secp} | {prev}")

    print(f"[ORACULOS AES] Evaluando {len(aes_cands)} candidatos sobre 3 blobs x 2 MDs...")
    aes_hits = []
    for cand in aes_cands:
        for blob_n, braw in BLOBS.items():
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(braw, cand, md=md)
                if res is not None:
                    aes_hits.append((blob_n, md, cand[:60], res))
                    print(f"  [HIT!] blob={blob_n} md={md} cand={cand[:60]} -> {res['tipo']}")

    print(f"[RESUMEN EXP 475] Tiempo: {time.time() - t0:.2f}s | AESHits: {len(aes_hits)}")


if __name__ == "__main__":
    main()
