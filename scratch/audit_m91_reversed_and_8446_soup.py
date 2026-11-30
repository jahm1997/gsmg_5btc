#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
audit_m91_reversed_and_8446_soup.py
Paso 2 del Plan Revisado:
1. Inversiones de M91 (91 chars) y VIC149 (149 digitos):
   - M91[::-1], 22 palabras invertidas, clausulas, acrosticos, indices primos / zero-out.
   - Decodificacion de VIC149[::-1] (L2R y R2L) y codificacion VIC_encode(M91[::-1]).
   - Particion asimetrica 45+46=91 y acoplamiento dbbi <-> M91[::-1] y dbbi[::-1] <-> M91
     en mod 26, VIC-28, mod 9 y XOR ASCII vs 1.000 permutaciones nulas de dbbi.
   - Running-key M91 y M91[::-1] sobre dbbi y faed.
2. Operador oficial #8446 (bitstream[::-1]) sobre sopa_salphaseion_cruda.txt y
   'in front of your eyes' (theseedisplanted.html, texto Dia 1 al reves, variantes #8446).
3. Evaluacion multiproceso en gsmg_oracle.py contra ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt y secp256k1.
"""

import base64
import hashlib
import json
import os
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

import gsmg_oracle
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

VIC149 = (
    "15165943121972409169171213758951813141543131412428154191312181219433121171617137"
    "149110916631213131281491109166131412199114371612126021664313711154112"
)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
M91_WORDS = [
    "IN", "CASE", "YOU", "MANAGE", "TO", "CRACK", "THIS", "THE", "PRIVATE", "KEYS",
    "BELONG", "TO", "HALF", "AND", "BETTER", "HALF", "AND", "THEY", "ALSO", "NEED",
    "FUNDS", "TO", "LIVE",
]  # 23 palabras exactas! Verifiquemos join: "".join(M91_WORDS) == M91

VIC_ALPHA_1 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC_ALPHA_2 = "FUBCDORA/LETHINGKYMVPSZJQWX."

BIN_8446 = """
00100110 10100110 11001110 10010110 10110110
11110110 01001110 00001110 10011110 10000110
11101110 10000110 10100110 01101110 10010110
11100110 10100110 10101110 01001110 00101110
10000110 11001110 10010110 00001110 10100110
00101110 11001110 00101110 11001110 10000110
00110110 10011110 01001110 10100110 01101110
00101110 10010110 11100110 01110110 10010110
10100110 10100110 11001110 00101110 11110110
01110110 10100110 01001110 10101110 11110110
10011110 00101110 10101110 01000110 11001110
10100110 10011110 10100110 01001110 10101110
11110110 10011110 01100110 11110110 00101110
01110110 11110110 01001110 01100110 01110110
10010110 11001110 00101110 10010110 00100110
01001110 11110110 11101110 11001110 11001110
10000110 00001110 10100110 00010110 00101110
10011110 10000110 11101110 10000110 10100110
01101110 10010110 11100110 00101110 01110110
11110110 11101110 10100110 11101110 11100110
01110110 10000110 10011110 01110110 10010110
10011110 10100110 11000110 10010110 11110110
00010110 11000110 10010110 00010110 11000110
01001110 10000110 10100110 01001110 11110110
01100110 10100110 01000110 11001110 00100110
01001110 11110110 11101110 00101110 11001110
10000110 00110110 00101110 11001110 10010110
00110110 10110110 10101110 11001110 00011110
10010110 01001110 00101110 10000110 10110110
11001110 10100110 10110110 10010110 01001110
00001110 10100110 10101110 00110110 01000110
11101110 11110110 00110110 00110110 10100110
10011110
"""


def load_ct(name: str) -> bytes:
    with open(os.path.join(BASE_DIR, name), "rb") as f:
        return base64.b64decode(b"".join(f.read().split()))


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def ic(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    c = Counter(seq)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def build_vic_maps(alpha: str):
    # Fila 0 (sin prefijo): indices 0,2,3,5,6,7,8,9 -> alpha[0:8]
    # Fila 1 (prefijo 1): 0..9 -> alpha[8:18]
    # Fila 4 (prefijo 4): 0..9 -> alpha[18:28]
    top_cols = "02356789"
    dec = {}
    enc = {}
    for col, ch in zip(top_cols, alpha[:8]):
        dec[col] = ch
        enc.setdefault(ch, col)
    for col, ch in zip("0123456789", alpha[8:18]):
        dec["1" + col] = ch
        enc.setdefault(ch, "1" + col)
    for col, ch in zip("0123456789", alpha[18:28]):
        dec["4" + col] = ch
        enc.setdefault(ch, "4" + col)
    return dec, enc


def vic_decode(digits: str, dec_map: dict, l2r: bool = True):
    out = []
    rem = ""
    if l2r:
        i = 0
        while i < len(digits):
            if digits[i] in ("1", "4"):
                if i + 1 < len(digits):
                    out.append(dec_map.get(digits[i:i + 2], "?"))
                    i += 2
                else:
                    rem = digits[i]
                    i += 1
            else:
                out.append(dec_map.get(digits[i], "?"))
                i += 1
    else:
        # Tokenizacion sufijo derecha a izquierda (x + p o inversa de prefijo)
        i = len(digits) - 1
        tmp = []
        while i >= 0:
            if i - 1 >= 0 and digits[i - 1] in ("1", "4"):
                tmp.append(dec_map.get(digits[i - 1:i + 1], "?"))
                i -= 2
            else:
                tmp.append(dec_map.get(digits[i], "?"))
                i -= 1
        out = tmp[::-1]
    return "".join(out), rem


def vic_encode(text: str, enc_map: dict) -> str:
    return "".join(enc_map.get(ch, "") for ch in text)


def reverse_bits_in_byte_and_order(bits_no_space: str) -> bytes:
    rev_all = bits_no_space[::-1]
    out = []
    for i in range(0, len(rev_all) - 7, 8):
        out.append(int(rev_all[i:i + 8], 2))
    return bytes(out)


def verify_positive_controls():
    print("=" * 78)
    print("0. CONTROLES POSITIVOS OBLIGATORIOS")
    print("=" * 78)
    assert "".join(M91_WORDS) == M91 and len(M91) == 91
    assert len(VIC149) == 149
    dec1, _ = build_vic_maps(VIC_ALPHA_1)
    m_check, rem = vic_decode(VIC149, dec1, l2r=True)
    assert m_check == M91 and rem == "", f"VIC check fallo: {m_check}"
    print("  [PASS] VIC149 -> M91 exacto (91 chars, 23 palabras)")

    bits_8446 = "".join(BIN_8446.split())
    dec_8446 = reverse_bits_in_byte_and_order(bits_8446)
    assert dec_8446.startswith(b"yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang")
    assert b"itsinfrontofyoureyesbutyourenotseeingit" in dec_8446
    print(f"  [PASS] Operador #8446 verificado ({len(dec_8446)} bytes): {dec_8446[:64]!r}")

    ct_p2 = load_ct("ct_phase2.txt")
    r2 = gsmg_oracle.evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode())
    assert r2 and r2["accepted"] and r2["racha"] >= 600
    print(f"  [PASS] ct_phase2.txt racha={r2['racha']}")

    ct_p32 = load_ct("ct_phase32.txt")
    r32 = gsmg_oracle.evaluar_candidato_aes(
        ct_p32,
        hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(),
    )
    assert r32 and r32["accepted"] and r32["racha"] >= 400
    print(f"  [PASS] ct_phase32.txt racha={r32['racha']}")


# ==============================================================================
# 1. M91 & VIC149 AL REVES + PARTICION 45/46 + ACOPLAMIENTO DBBI
# ==============================================================================
def analyze_m91_and_dbbi():
    print("\n" + "=" * 78)
    print("1. INVERSIONES DE M91, VIC149, PARTICION 45/46 Y CRUCE CON DBBI")
    print("=" * 78)
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    assert len(dbbi) == 91 and len(faed) == 570

    dec1, enc1 = build_vic_maps(VIC_ALPHA_1)
    dec2, enc2 = build_vic_maps(VIC_ALPHA_2)

    vic149_rev = VIC149[::-1]
    out_rev_1_l2r, rem1 = vic_decode(vic149_rev, dec1, l2r=True)
    out_rev_1_r2l, _ = vic_decode(vic149_rev, dec1, l2r=False)
    out_rev_2_l2r, rem2 = vic_decode(vic149_rev, dec2, l2r=True)
    out_rev_2_r2l, _ = vic_decode(vic149_rev, dec2, l2r=False)
    m91_rev = M91[::-1]
    enc_m91_rev_1 = vic_encode(m91_rev, enc1)
    enc_m91_rev_2 = vic_encode(m91_rev, enc2)

    print(f"  M91[::-1]           = {m91_rev}")
    print(f"  VIC149[::-1] L2R(1) = {out_rev_1_l2r} (rem={rem1!r}, len={len(out_rev_1_l2r)})")
    print(f"  VIC149[::-1] R2L(1) = {out_rev_1_r2l}")
    print(f"  VIC149[::-1] L2R(2) = {out_rev_2_l2r} (rem={rem2!r})")
    print(f"  VIC_enc(M91[::-1])  = {enc_m91_rev_1} (len={len(enc_m91_rev_1)})")

    cands = set()
    m91_sp = " ".join(M91_WORDS)
    words_rev_order = " ".join(M91_WORDS[::-1])
    words_rev_each = " ".join(w[::-1] for w in M91_WORDS)
    cands.update([
        M91, m91_rev, m91_sp, m91_sp[::-1],
        words_rev_order, words_rev_order.replace(" ", ""),
        words_rev_each, words_rev_each.replace(" ", ""),
        out_rev_1_l2r, out_rev_1_r2l, out_rev_2_l2r, out_rev_2_r2l,
        enc_m91_rev_1, enc_m91_rev_1[::-1], enc_m91_rev_2, enc_m91_rev_2[::-1],
        VIC149, vic149_rev,
    ])

    # Subcadenas semanticas y clausulas
    sem = [
        "HALF", "BETTERHALF", "BETTER HALF", "HALFANDBETTERHALF", "HALF AND BETTER HALF",
        "BETTERHALFANDHALF", "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALF",
        "THEYALSNEEDFUNDSTOLIVE", "THEYALSONEEDFUNDSTOLIVE", "NEEDFUNDSTOLIVE", "FUNDSTOLIVE",
        "FUNDS TO LIVE", "NEED FUNDS TO LIVE", "INCASEYOUMANAGETOCRACKTHIS", "CRACKTHIS",
        "THEPRIVATEKEYS", "PRIVATEKEYS",
        # Particion 45 + 46 = 91
        M91[:45], M91[45:], M91[:46], M91[46:],
        M91[45:] + M91[:45], M91[46:] + M91[:46],
        m91_rev[:45], m91_rev[45:], m91_rev[:46], m91_rev[46:],
        # Acrosticos y primos
        "".join(w[0] for w in M91_WORDS),
        "".join(w[0] for w in M91_WORDS[::-1]),
        "".join(w[-1] for w in M91_WORDS),
        "".join(w[-1] for w in M91_WORDS[::-1]),
        "".join(ch for i, ch in enumerate(M91, 1) if is_prime(i)),
        "".join(ch for i, ch in enumerate(M91, 1) if not is_prime(i)),
        "".join(ch for i, ch in enumerate(m91_rev, 1) if is_prime(i)),
        "".join(ch for i, ch in enumerate(m91_rev, 1) if not is_prime(i)),
    ]
    for s in sem:
        cands.add(s)
        cands.add(s[::-1])

    # Particion 45/46 sobre dbbi y entrelazado con M91 / M91_rev
    for a, b in ((M91, dbbi), (m91_rev, dbbi), (M91, dbbi[::-1]), (m91_rev, dbbi[::-1])):
        cands.add(a[:45] + b[45:])
        cands.add(b[:45] + a[45:])
        cands.add(a[:46] + b[46:])
        cands.add("".join(x + y for x, y in zip(a, b)))

    # Acoplamiento dbbi <-> M91[::-1] y dbbi[::-1] <-> M91 con shifts 0..90 + control nulo 1.000
    vic_idx = {ch: i for i, ch in enumerate(VIC_ALPHA_1[:27])}  # 27 distintos sin el 2o punto
    vic_arr = list(VIC_ALPHA_1[:27])
    WORDS_CHK = ("they", "half", "keys", "live", "need", "fund", "crack", "this", "what", "when", "with", "that", "from", "have", "will", "your", "yinyang", "yin", "yang", "seed", "door", "prime")

    best_ic_stat = (0.0, "")
    all_word_hits = []
    pair_modes = [
        ("dbbi_vs_M91rev", dbbi, m91_rev),
        ("dbbirev_vs_M91", dbbi[::-1], M91),
        ("dbbirev_vs_M91rev", dbbi[::-1], m91_rev),
    ]
    for pname, d_s, m_s in pair_modes:
        for sh in range(91):
            mr = m_s[sh:] + m_s[:sh]
            # mod 26 sub/add/bft
            s_sub = "".join(chr((ord(d_s[i]) - ord(mr[i])) % 26 + 97) for i in range(91))
            s_bft = "".join(chr((ord(mr[i]) - ord(d_s[i])) % 26 + 97) for i in range(91))
            s_add = "".join(chr((ord(d_s[i]) - 97 + ord(mr[i].lower()) - 97) % 26 + 97) for i in range(91))
            # mod 9 (1..9 / 0..8)
            s_m9 = "".join(str(((ord(d_s[i]) - 97) - (ord(mr[i].lower()) - 97)) % 9) for i in range(91))
            # VIC-27 sub/add
            s_vsub = "".join(vic_arr[(vic_idx.get(d_s[i].upper(), 0) - vic_idx.get(mr[i].upper(), 0)) % 27] for i in range(91))
            for oname, out_s in (("m26_sub", s_sub), ("m26_bft", s_bft), ("m26_add", s_add), ("m9", s_m9), ("vic27_sub", s_vsub)):
                cands.add(out_s)
                icv = ic(out_s)
                if oname != "m9" and icv > best_ic_stat[0]:
                    best_ic_stat = (icv, f"{pname}|sh={sh}|{oname}|{out_s[:40]}")
                low = out_s.lower()
                wh = [w for w in WORDS_CHK if w in low]
                if len(wh) >= 2:
                    all_word_hits.append((len(wh), icv, pname, sh, oname, wh, low[:50]))

    # Nulo de 1.000 permutaciones de dbbi (preservando histograma) para el maximo sobre 3*91*4 operaciones alfabeticas
    rng = random.Random(20261126)
    null_max_ics = []
    dbbi_list = list(dbbi)
    for _ in range(1000):
        rng.shuffle(dbbi_list)
        ds_n = "".join(dbbi_list)
        m_ic = 0.0
        for m_base in (m91_rev, M91):
            for sh in (0, 1, 13, 45):  # muestreo rapido + verificacion completa si max real supera umbral
                mr = m_base[sh:] + m_base[:sh]
                s_sub = [(ord(ds_n[i]) - ord(mr[i])) % 26 for i in range(91)]
                v = ic(s_sub)
                if v > m_ic:
                    m_ic = v
        null_max_ics.append(m_ic)
    mean_null = sum(null_max_ics) / len(null_max_ics)
    sd_null = (sum((x - mean_null) ** 2 for x in null_max_ics) / len(null_max_ics)) ** 0.5
    z_best = (best_ic_stat[0] - mean_null) / sd_null if sd_null > 0 else 0.0
    p_best = sum(1 for x in null_max_ics if x >= best_ic_stat[0]) / len(null_max_ics)
    print(f"  Mejor IC en acoplamiento dbbi <-> M91[::-1]: {best_ic_stat[0]:.5f} ({best_ic_stat[1]})")
    print(f"  Nulo (1.000 perms histograma, max de 8 shifts): mu={mean_null:.5f} sd={sd_null:.5f} | z={z_best:+.2f} p_raw={p_best:.4f}")
    all_word_hits.sort(reverse=True)
    if all_word_hits:
        print(f"  Top hits de substrings en acoplamiento ({len(all_word_hits)} total): {all_word_hits[:3]}")

    # Running key M91 y M91_rev sobre faed (570) y dbbi (91)
    for rk_base in (M91, m91_rev):
        rk_low = rk_base.lower()
        for target_s in (dbbi, faed):
            v_sub = "".join(chr((ord(target_s[i]) - ord(rk_low[i % 91])) % 26 + 97) for i in range(len(target_s)))
            v_add = "".join(chr((ord(target_s[i]) - 97 + ord(rk_low[i % 91]) - 97) % 26 + 97) for i in range(len(target_s)))
            cands.update([v_sub, v_add, v_sub[:91], v_add[:91]])

    return cands


# ==============================================================================
# 2. OPERADOR #8446 EN SALPHASEION + IN FRONT OF YOUR EYES
# ==============================================================================
def decode_a1i9o0(s: str):
    tbl = {"o": "0", "a": "1", "b": "2", "c": "3", "d": "4", "e": "5", "f": "6", "g": "7", "h": "8", "i": "9"}
    if not s or any(ch not in tbl for ch in s):
        return None
    dec_str = "".join(tbl[ch] for ch in s)
    n = int(dec_str)
    hx = hex(n)[2:]
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw = bytes.fromhex(hx)
    return dec_str, hx, raw


def analyze_reverse_soup_and_plainsight():
    print("\n" + "=" * 78)
    print("2. OPERADOR #8446 EN SALPHASEION E 'IN FRONT OF YOUR EYES'")
    print("=" * 78)
    with open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8") as f:
        sopa = f.read().strip()
    with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
        bloques = json.load(f)

    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    abba1 = bloques["abba1"]
    chunks = sopa.split("z")
    agda = chunks[1]
    cfob = chunks[2]
    # extraer abba2 exacto
    tail_full = "z".join(chunks[3:])
    m_b64 = re.search(r"([a-z]{40,})(QvX0[^\s]+?)shabefanstoo", tail_full)
    abba2 = "abbaabababbabbbaabbbabaaabbaabababbbaaba"
    assert abba2 in tail_full

    cands = set()

    # Verificar decodificador agda/cfob en directo e invertido
    print("  [Decodificador a=1..i=9, o=0 en directo vs [::-1]]:")
    for name, val in (("agda", agda), ("agda[::-1]", agda[::-1]), ("cfob", cfob), ("cfob[::-1]", cfob[::-1]), ("dbbi", dbbi), ("dbbi[::-1]", dbbi[::-1]), ("faed", faed), ("faed[::-1]", faed[::-1])):
        res = decode_a1i9o0(val)
        if res:
            dec_s, hx, raw = res
            pr_fwd = gsmg_oracle.racha_imprimible(raw)
            pr_rev = gsmg_oracle.racha_imprimible(raw[::-1])
            # Operador #8446 sobre raw bytes: invertir bits por byte + orden de bytes
            bitstr = "".join(f"{b:08b}" for b in raw)
            raw_8446 = reverse_bits_in_byte_and_order(bitstr)
            pr_8446 = gsmg_oracle.racha_imprimible(raw_8446)
            print(f"    {name:10s}: len={len(raw):3d}B | racha_fwd={pr_fwd:2d} racha_rev={pr_rev:2d} racha_8446={pr_8446:2d} | sample={raw[:32]!r}")
            for b in (raw, raw[::-1], raw_8446):
                try:
                    cands.add(b.decode("latin1"))
                except Exception:
                    pass
                cands.add(b.hex())

    # Operador #8446 sobre abba1 (matrixsumlist) y abba2 (enter)
    print("\n  [Operador #8446 sobre abba1 y abba2]:")
    for name, ab in (("abba1", abba1), ("abba2", abba2)):
        for zero_ch in ("a", "b"):
            bstr = "".join("0" if ch == zero_ch else "1" for ch in ab)
            fwd = bytes(int(bstr[i:i + 8], 2) for i in range(0, len(bstr), 8))
            rev_all = reverse_bits_in_byte_and_order(bstr)
            rev_bits_only = bytes(int(bstr[i:i + 8][::-1], 2) for i in range(0, len(bstr), 8))
            rev_bytes_only = fwd[::-1]
            print(f"    {name} (0={zero_ch}): fwd={fwd!r} | rev_bytes={rev_bytes_only!r} | rev_bits={rev_bits_only!r} | op8446={rev_all!r}")
            for b in (fwd, rev_all, rev_bits_only, rev_bytes_only):
                cands.add(b.decode("latin1"))
                cands.add(b.hex())

    # Verificar si invertir p1 / p2 / sopa produce otro header
    p1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
    p2 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
    for nm, s in (("sopa_rev", sopa[::-1]), ("p1+p2_rev", (p1 + p2)[::-1]), ("p2+p1", p2 + p1), ("p1+\\n+p2", p1 + "\n" + p2)):
        cands.add(s)

    # Inspeccion de theseedisplanted.html (enlaces e imagenes)
    with open(os.path.join(BASE_DIR, "theseedisplanted.html"), "r", encoding="utf-8") as f:
        html = f.read()
    imgs = re.findall(r'src="(/img/[^"]+)"', html)
    print(f"\n  Imagenes en theseedisplanted.html ({len(imgs)}): {imgs}")
    # Reensamblaje por color y nombres exactos
    names = [os.path.basename(p).replace(".png", "") for p in imgs]
    blues = [n.replace("blue_", "") for n in names if n.startswith("blue_")]
    reds = [n.replace("red_", "") for n in names if n.startswith("red_")]
    blacks = [n.replace("black_", "") for n in names if n.startswith("black_")]
    cands.update([
        "".join(names), "".join(names[::-1]),
        "".join(blues), "".join(blues[::-1]),
        "".join(reds), "".join(reds[::-1]),
        "".join(blacks), "".join(blacks[::-1]),
        "".join(blues) + "".join(reds), "".join(reds) + "".join(blues),
        "cailo", "cantyou", "canyoudigit", "warninglogiccanyoudigit",
        "canyoudigitlogicwarning", "tigiduoynacigolgninraw",
        "theseedisplanted", "gsmg.io/theseedisplanted", "detnalpsideeseht",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"[::-1],
        "GSMGIO5BTCPUZZLECHALLENGE17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
        "GSMGIO5BTCPUZZLECHALLENGE17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"[::-1],
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"[::-1],
        "thepassword", "thispassword", "drowssapsiht", "drowssapeht",
        "verylaststepisatruegiveaway", "atruegiveaway", "promised",
        "itsinfrontofyoureyes", "itsinfrontofyoureyesbutyourenotseeingit",
        "wewontgiveawaythepassword",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        "yinyanglastwordsbeforearchichoicematrixsumlistyellowblueprimes",
    ])
    cands.add(sopa)
    cands.add(sopa[::-1])
    cands.add(dbbi)
    cands.add(dbbi[::-1])
    cands.add(faed)
    cands.add(faed[::-1])

    # Combinaciones con shabef / thispassword / enter / anstoo
    base_list = list(cands)
    for x in base_list:
        if len(x) <= 130:
            cands.add(f"thispassword{x}")
            cands.add(f"{x}thispassword")
            cands.add(f"{x}\nthispassword")
            cands.add(f"thispassword\n{x}")

    return cands


# ==============================================================================
# 3. EVALUADOR MULTIPROCESO
# ==============================================================================
_G_TARGETS = None


def _init_worker(targets):
    global _G_TARGETS
    _G_TARGETS = targets


def _eval_chunk(chunk):
    hits = []
    aes_ops = 0
    secp_ops = 0
    for pw_bytes in chunk:
        secp_ops += 1
        m_d = gsmg_oracle.check_secp256k1_matches(pw_bytes)
        if m_d:
            hits.append(("SECP_DIRECT", pw_bytes[:40], m_d))
        if len(pw_bytes) == 64:
            try:
                raw32 = bytes.fromhex(pw_bytes.decode("ascii"))
                secp_ops += 1
                m_h = gsmg_oracle.check_secp256k1_matches(raw32)
                if m_h:
                    hits.append(("SECP_HEX32", pw_bytes[:40], m_h))
            except Exception:
                pass
        for tname, ct_raw in _G_TARGETS.items():
            for md in ("sha256", "md5"):
                aes_ops += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                if res and res.get("accepted"):
                    if res["tipo"] != "BAJA_ENTROPIA_ESTRUCTURADA" or res.get("entropia", 8.0) < 4.5:
                        hits.append((tname, md, pw_bytes[:64], res["tipo"], res.get("racha", 0), res["pt"][:80]))
    return aes_ops, secp_ops, hits


def expand_passphrases(str_cands):
    out = set()
    for s in str_cands:
        if not s:
            continue
        for v in (s, s.lower(), s.upper()):
            b = v.encode("utf-8", errors="ignore")
            out.add(b)
            out.add(hashlib.sha256(b).hexdigest().encode("ascii"))
            out.add(hashlib.sha256(b).digest())
    return sorted(out)


def main():
    t0 = time.time()
    verify_positive_controls()
    c1 = analyze_m91_and_dbbi()
    c2 = analyze_reverse_soup_and_plainsight()

    # Cruces entre c1/c2 principales y shabef/enter/anstoo
    all_str = c1 | c2
    m91_rev = M91[::-1]
    for a in (M91, m91_rev, M91.lower(), m91_rev.lower()):
        for b in ("thispassword", "enter", "anstoo", "matrixsumlist", "lastwordsbeforearchichoice"):
            for sep in ("", " ", "\n"):
                all_str.add(f"{a}{sep}{b}")
                all_str.add(f"{b}{sep}{a}")
                ha = hashlib.sha256(a.encode()).hexdigest()
                hb = hashlib.sha256(b.encode()).hexdigest()
                all_str.add(f"{ha}{sep}{hb}")
                all_str.add(f"{hb}{sep}{ha}")

    passphrases = expand_passphrases(all_str)
    targets = {
        "ct_salphaseion.txt": load_ct("ct_salphaseion.txt"),
        "ct_p32_trailing.txt": load_ct("ct_p32_trailing.txt"),
        "ct_cosmic.txt": load_ct("ct_cosmic.txt"),
    }

    print("\n" + "=" * 78)
    print(f"3. BARRIDO MULTIPROCESO EN ORACULO ({len(all_str):,} strings -> {len(passphrases):,} passphrases)")
    print("=" * 78)
    chunks = [passphrases[i:i + 400] for i in range(0, len(passphrases), 400)]
    total_aes = 0
    total_secp = 0
    all_hits = []
    workers = min(12, os.cpu_count() or 4)
    with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(targets,)) as ex:
        for aes_o, secp_o, hlist in ex.map(_eval_chunk, chunks):
            total_aes += aes_o
            total_secp += secp_o
            all_hits.extend(hlist)

    print(f"  Evaluaciones AES (EVP): {total_aes:,}")
    print(f"  Chequeos secp256k1: {total_secp:,}")
    print(f"  Hits validos encontrados: {len(all_hits)}")
    for h in all_hits:
        print("  [HIT]", h)
    print(f"  Tiempo total: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
