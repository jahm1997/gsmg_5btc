#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 155: Cruce de YOUWON, head_21 y tail_64 contra salph_inner, p32_trailing y cosmic.
- head_21: 'VOZIJBDTIQBRGVEOMZNBC' (21 letras antes de YOUWON)
- YOUWON: 'YOUWON' (6 letras en posición 21..26)
- tail_64: 'XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA' (64 letras tras YOUWON)
- Combinaciones con las dos mitades de salph_inner y fórmulas cósmicas.
"""
import base64, hashlib, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    h = hashlib.sha256(pw.encode()).hexdigest()
    passwords.add(h)

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(p_cand, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio >= 0.65 or any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]):
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡DESCIFRADO EXITOSO EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

head_21 = "VOZIJBDTIQBRGVEOMZNBC"
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

candidates = [
    # 1. head_21 solo (mayus / minus)
    (head_21, "head_21_UPPER"),
    (head_21.lower(), "head_21_lower"),
    # 2. tail_64 solo (mayus / minus)
    (tail_64, "tail_64_UPPER"),
    (tail_64.lower(), "tail_64_lower"),
    # 3. YOUWON solo
    ("YOUWON", "YOUWON_UPPER"),
    ("youwon", "youwon_lower"),
    # 4. Concatenaciones
    (head_21 + "YOUWON", "head_21_YOUWON"),
    ((head_21 + "YOUWON").lower(), "head_21_YOUWON_lower"),
    ("YOUWON" + tail_64, "YOUWON_tail_64"),
    (("YOUWON" + tail_64).lower(), "YOUWON_tail_64_lower"),
    (head_21 + tail_64, "head_21_tail_64"),
    ((head_21 + tail_64).lower(), "head_21_tail_64_lower"),
    (head_21 + "YOUWON" + tail_64, "full_diff"),
    ((head_21 + "YOUWON" + tail_64).lower(), "full_diff_lower"),
    # 5. Con 'ourfirsthintisyourlastcommand'
    (head_21.lower() + "ourfirsthintisyourlastcommand", "head_21_firsthint"),
    ("ourfirsthintisyourlastcommand" + head_21.lower(), "firsthint_head_21"),
    (tail_64.lower() + "anstoo", "tail_64_anstoo"),
    ("anstoo" + tail_64.lower(), "anstoo_tail_64"),
    # 6. Como yinyang en Cosmic Duality
    # ybp + msl + last + yinyang
    # ybp = "23711131723519", msl = "6108766549978798108108736759668", last = "theone"
    ("237111317235196108766549978798108108736759668theone" + head_21.lower(), "cosmic_yinyang_head21"),
    ("237111317235196108766549978798108108736759668theone" + tail_64.lower(), "cosmic_yinyang_tail64"),
    ("237111317235196108766549978798108108736759668theone" + "youwon", "cosmic_yinyang_youwon"),
    ("237111317235196108766549978798108108736759668ciaobella" + head_21.lower(), "cosmic_cb_head21"),
    ("237111317235196108766549978798108108736759668ciaobella" + tail_64.lower(), "cosmic_cb_tail64"),
    ("237111317235196108766549978798108108736759668ciaobella" + "youwon", "cosmic_cb_youwon"),
]

print(f"Probando {len(candidates)} candidatos de YOUWON / head_21 / tail_64 contra los 4 oráculos...")
hits = 0
for cand, desc in candidates:
    if test_pw(cand, desc):
        hits += 1
        break

if hits == 0:
    print("Ninguna combinación directa de YOUWON/head/tail abrió los oráculos.")

