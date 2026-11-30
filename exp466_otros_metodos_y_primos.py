#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 466 — Otros metodos de desencriptacion + Poda/Extraccion de Primos (C5/C6) + H8 + s0 vs faed

Cubre exactamente lo que falto en EXP 465:
1. Metodos clasicos adicionales sobre dbbi, s0, faed y los 436 tokens VIC de faed:
   - Autokey Vigenere & Autokey Beaufort (con claves de ing3 + fuente + segmentos s0)
   - Rail Fence (2..14 rieles)
   - Transposicion columnar (con claves de ing3 + fuente)
   - Cruce directo s0 <-> faed (suma/resta mod 26, XOR, y segmentos de s0 como clave)
2. Reglas C5 / C6 / C11 / C15:
   - Extraccion y eliminacion de posiciones primas en dbbi (91), faed (570) y dbbi+faed (661 -> 121=11^2)
   - Ancla #FEFEFE (104 / 163) y ASCII 127 (DEL / XOR 127)
3. Regla H8 (bit-reverse por byte + byte-reverse) sobre streams binarios de puzzle.png y salidas.
4. Evaluacion contra Gate C7 ("yinyang"/"yingyang"/"salvation"/ingles) y los 3 oraculos AES reales.
"""

import base64
import hashlib
import json
import os
import time
from collections import Counter
from gsmg_oracle import evaluar_candidato_aes

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    bloques = json.load(f)

DBBI = bloques["dbbi"]
FAED = bloques["faed"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
s0 = "".join(chr(((ord(DBBI[i]) - ord(M91[i])) % 26) + 97) for i in range(91))
s0_segs = s0.split("x")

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


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, int(n ** 0.5) + 1):
        if n % d == 0:
            return False
    return True


def rev_bits_byte(b: int) -> int:
    return int(f"{b:08b}"[::-1], 2)


def h8_transform(data: bytes) -> bytes:
    return bytes(rev_bits_byte(b) for b in data)[::-1]


def index_of_coincidence(text: str) -> float:
    letters = [c for c in text.lower() if "a" <= c <= "z"]
    n = len(letters)
    if n < 2:
        return 0.0
    freq = Counter(letters)
    return sum(v * (v - 1) for v in freq.values()) / (n * (n - 1))


def autokey_vigenere_dec(ct: str, key: str) -> str:
    k = [ord(c) - 97 for c in key.lower() if "a" <= c <= "z"]
    if not k:
        return ct
    out = []
    for c in ct.lower():
        if "a" <= c <= "z":
            x = ord(c) - 97
            s = k.pop(0)
            p = (x - s) % 26
            out.append(chr(p + 97))
            k.append(p)
        else:
            out.append(c)
    return "".join(out)


def autokey_beaufort_dec(ct: str, key: str) -> str:
    k = [ord(c) - 97 for c in key.lower() if "a" <= c <= "z"]
    if not k:
        return ct
    out = []
    for c in ct.lower():
        if "a" <= c <= "z":
            x = ord(c) - 97
            s = k.pop(0)
            p = (s - x) % 26
            out.append(chr(p + 97))
            k.append(p)
        else:
            out.append(c)
    return "".join(out)


def rail_fence_dec(ct: str, rails: int) -> str:
    if rails <= 1 or rails >= len(ct):
        return ct
    n = len(ct)
    pattern = []
    r, step = 0, 1
    for _ in range(n):
        pattern.append(r)
        if r == 0:
            step = 1
        elif r == rails - 1:
            step = -1
        r += step
    pos_by_rail = [[] for _ in range(rails)]
    for idx, pr in enumerate(pattern):
        pos_by_rail[pr].append(idx)
    res = [""] * n
    ci = 0
    for pr in range(rails):
        for idx in pos_by_rail[pr]:
            res[idx] = ct[ci]
            ci += 1
    return "".join(res)


def columnar_dec(ct: str, key: str) -> str:
    cols = len(key)
    if cols <= 1 or cols >= len(ct):
        return ct
    order = sorted(range(cols), key=lambda i: (key[i], i))
    rows = len(ct) // cols
    rem = len(ct) % cols
    col_lens = [rows + (1 if c < rem else 0) for c in range(cols)]
    grid = [""] * cols
    pos = 0
    for c in order:
        ln = col_lens[c]
        grid[c] = ct[pos : pos + ln]
        pos += ln
    out = []
    for r in range(rows + (1 if rem else 0)):
        for c in range(cols):
            if r < len(grid[c]):
                out.append(grid[c][r])
    return "".join(out)


def vigenere_dec(ct: str, key: str) -> str:
    k = [ord(c) - 97 for c in key.lower() if "a" <= c <= "z"]
    if not k:
        return ct
    out = []
    ki = 0
    for c in ct.lower():
        if "a" <= c <= "z":
            out.append(chr(((ord(c) - 97 - k[ki % len(k)]) % 26) + 97))
            ki += 1
        else:
            out.append(c)
    return "".join(out)


GATE_KEYWORDS = (
    "yinyang",
    "yingyang",
    "ying yang",
    "yin yang",
    "salvation",
    "privatekey",
    "private key",
    "bitcoin",
    "thepassword",
    "passwordis",
)


def check_gate(label: str, text: str, hits: list):
    low = text.lower()
    for kw in GATE_KEYWORDS:
        if kw in low:
            hits.append((label, f"KEYWORD:{kw}", text[:120]))
            return
    distinct = len(set(c for c in low if "a" <= c <= "z"))
    if len(low) >= 40 and distinct >= 14:
        ic = index_of_coincidence(low)
        if ic >= 0.063:
            hits.append((label, f"HIGH_IC:{ic:.4f}", text[:120]))


def main():
    t0 = time.time()
    text_hits = []
    aes_cands: set[bytes] = set()

    def add_str(s: str):
        b = s.encode("utf-8", errors="ignore")
        aes_cands.add(b)
        aes_cands.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    # VIC 436 tokens -> ESTONIA top-row
    faed_19 = "".join(str(ord(c) - 96) for c in FAED)
    vic_tokens = []
    i = 0
    while i < len(faed_19):
        if faed_19[i] in ("7", "9") and i + 1 < len(faed_19):
            vic_tokens.append(faed_19[i : i + 2])
            i += 2
        else:
            vic_tokens.append(faed_19[i])
            i += 1
    top_map = {"1": "i", "2": "t", "3": "a", "4": "n", "5": "e", "6": "o", "8": "s"}
    vic_estonia = "".join(top_map.get(t, "x") for t in vic_tokens)

    # 1. Cruce s0 <-> faed y segmentos de s0 como clave
    s0_plus_faed = "".join(chr(((ord(FAED[j]) - 97 + ord(s0[j % 91]) - 97) % 26) + 97) for j in range(570))
    s0_minus_faed = "".join(chr(((ord(FAED[j]) - 97 - (ord(s0[j % 91]) - 97)) % 26) + 97) for j in range(570))
    s0_xor_faed = bytes(ord(FAED[j]) ^ ord(s0[j % 91]) for j in range(570))
    for lbl, val in (
        ("faed+s0", s0_plus_faed),
        ("faed-s0", s0_minus_faed),
    ):
        check_gate(lbl, val, text_hits)
        check_gate(lbl + ":rev", val[::-1], text_hits)
        add_str(val)
    aes_cands.add(s0_xor_faed)
    aes_cands.add(hashlib.sha256(s0_xor_faed).hexdigest().encode("ascii"))

    # 2. Primos (C5/C6): extraer y eliminar posiciones primas (0-indexed y 1-indexed)
    combo661 = DBBI + FAED
    combo_s0_faed = s0 + FAED
    prime_targets = {
        "dbbi": DBBI,
        "s0": s0,
        "faed": FAED,
        "vic_estonia": vic_estonia,
        "combo661": combo661,
        "combo_s0_faed": combo_s0_faed,
    }
    prime_extracted = {}
    for tname, tval in prime_targets.items():
        for base_idx in (0, 1):
            only_p = "".join(c for idx, c in enumerate(tval) if is_prime(idx + base_idx))
            no_p = "".join(c for idx, c in enumerate(tval) if not is_prime(idx + base_idx))
            prime_extracted[f"{tname}_onlyp{base_idx}"] = only_p
            prime_extracted[f"{tname}_nop{base_idx}"] = no_p
            add_str(only_p)
            add_str(no_p)
            check_gate(f"{tname}_onlyp{base_idx}", only_p, text_hits)
            check_gate(f"{tname}_nop{base_idx}", no_p, text_hits)

    # 3. Autokey, Columnar y Rail Fence sobre los blancos abiertos y los extraidos por primos
    keys = [
        "ciaobellao",
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "shabef",
        "anstoo",
        "thematrixhasyou",
        "479484",
        "104",
        "163",
        "140",
        "yinyang",
        "yingyang",
    ] + s0_segs

    cipher_targets = {
        "dbbi": DBBI,
        "s0": s0,
        "faed": FAED,
        "vic_estonia": vic_estonia,
        "combo661_onlyp1": prime_extracted["combo661_onlyp1"],  # 121 chars (11x11!)
        "combo_s0_faed_onlyp1": prime_extracted["combo_s0_faed_onlyp1"],
    }

    for tname, tval in cipher_targets.items():
        for rails in range(2, 15):
            rf = rail_fence_dec(tval, rails)
            check_gate(f"{tname}:rail{rails}", rf, text_hits)
            check_gate(f"{tname}:rail{rails}:rev", rf[::-1], text_hits)
            add_str(rf)

        for k in keys:
            col = columnar_dec(tval, k)
            ak_v = autokey_vigenere_dec(tval, k)
            ak_b = autokey_beaufort_dec(tval, k)
            vig = vigenere_dec(tval, k)
            for mname, out in (("col", col), ("ak_vig", ak_v), ("ak_beau", ak_b), ("vig", vig)):
                check_gate(f"{tname}:{mname}:{k}", out, text_hits)
                check_gate(f"{tname}:{mname}:{k}:rev", out[::-1], text_hits)
                add_str(out)
                # Probar combinacion de transposicion + vigenere
                if mname == "col":
                    out2 = vigenere_dec(out, "ciaobellao")
                    check_gate(f"{tname}:col:{k}+vig:ciaobellao", out2, text_hits)
                    add_str(out2)

    # 4. XOR 127 (C15) y H8 sobre candidatos clave
    for base_s in (DBBI, s0, FAED, prime_extracted["combo661_onlyp1"]):
        b_raw = base_s.encode("ascii")
        b_x127 = bytes(x ^ 127 for x in b_raw)
        b_h8 = h8_transform(b_raw)
        aes_cands.add(b_x127)
        aes_cands.add(hashlib.sha256(b_x127).hexdigest().encode("ascii"))
        aes_cands.add(b_h8)
        aes_cands.add(hashlib.sha256(b_h8).hexdigest().encode("ascii"))

    print(f"[GATE C7] Hits de texto: {len(text_hits)}")
    for lbl, kind, prev in text_hits[:20]:
        print(f"  -> {lbl} [{kind}]: {prev}")

    print(f"[ORACULOS AES] Evaluando {len(aes_cands)} candidatos unicos sobre 3 blobs x 2 MDs...")
    aes_hits = []
    for cand in aes_cands:
        for bname, braw in BLOBS.items():
            for md in ("sha256", "md5"):
                res = evaluar_candidato_aes(braw, cand, md=md)
                if res is not None:
                    aes_hits.append((bname, md, cand[:80], res))
                    print(f"  [HIT!] blob={bname} md={md} cand={cand[:60]} -> {res['tipo']}")

    print(f"[RESUMEN EXP 466] Tiempo: {time.time() - t0:.2f}s | TextHits: {len(text_hits)} | AESHits: {len(aes_hits)}")


if __name__ == "__main__":
    main()
