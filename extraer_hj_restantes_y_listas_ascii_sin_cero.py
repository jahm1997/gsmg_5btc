#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 646:
- BLOQUE 1: Volcado íntegro de los 5 archivos hj_* restantes:
  hj_assets_js_views_reference.js, hj_content_matrix.js, hj_assets_js_views_intel.js,
  hj_assets_js_views_insights.js, hj_content_phases.js.
- BLOQUE 2: Simulación de perfil de frecuencias ("huella dactilar" a..i) de listas ASCII/Base-9/Octal/A1Z26
  sin ceros comparada contra dbbi (91) y faed (570), + decodificación Viterbi/DP de ambos bloques.
- BLOQUE 3: Evaluación en gsmg_oracle.py (EVP sha256/md5 + chequeo rápido de último bloque CBC con clave cruda 32B).
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import time
from collections import Counter, defaultdict
from pathlib import Path

from Crypto.Cipher import AES

from gsmg_oracle import (
    cargar_4_candados,
    decrypt_aes_cbc,
    evaluar_candidato_aes,
    openssl_kdf,
    unpad_pkcs7,
)

BASE_DIR = Path(__file__).resolve().parent


def run_positive_controls() -> list[str]:
    out = []
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode("utf-8")).hexdigest().encode("ascii")
        res = evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        out.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return out


def block1_dump_hj_files() -> str:
    files = [
        "hj_assets_js_views_reference.js",
        "hj_content_matrix.js",
        "hj_assets_js_views_intel.js",
        "hj_assets_js_views_insights.js",
        "hj_content_phases.js",
    ]
    out = ["=== BLOQUE 1: VOLCADO ÍNTEGRO DE LOS 5 ARCHIVOS `hj_*` RESTANTES ==="]
    for fn in files:
        p = BASE_DIR / fn
        txt = p.read_text(encoding="utf-8", errors="replace")
        out.append(f"\n--- ARCHIVO: `{fn}` ({p.stat().st_size:,} bytes, {len(txt.splitlines())} líneas) ---")
        out.append("```javascript")
        out.append(txt.rstrip())
        out.append("```")
    return "\n".join(out)


def to_base9(n: int) -> str:
    if n == 0:
        return "0"
    d = []
    while n > 0:
        d.append(str(n % 9))
        n //= 9
    return "".join(reversed(d))


def to_bijective_base9(n: int) -> str:
    # 1..9 -> '1'..'9'
    if n <= 0:
        return ""
    d = []
    while n > 0:
        n -= 1
        d.append(str((n % 9) + 1))
        n //= 9
    return "".join(reversed(d))


def enc_corpus(text: str, mode: str) -> str:
    res = []
    for ch in text:
        o = ord(ch)
        if mode == "ASCII_dec_no0":
            s = str(o).replace("0", "")
            res.append("".join(chr(ord("a") + int(x) - 1) for x in s if x != "0"))
        elif mode == "ASCII_oct_no0":
            s = oct(o)[2:].replace("0", "")
            res.append("".join(chr(ord("a") + int(x) - 1) for x in s if x != "0"))
        elif mode == "ASCII_base9_08":
            s = to_base9(o)
            res.append("".join(chr(ord("a") + int(x)) for x in s))
        elif mode == "ASCII_base9_bij":
            s = to_bijective_base9(o)
            res.append("".join(chr(ord("a") + int(x) - 1) for x in s))
        elif mode == "A1Z26_dec_no0":
            if "a" <= ch.lower() <= "z":
                v = ord(ch.lower()) - ord("a") + 1
                s = str(v).replace("0", "")
                res.append("".join(chr(ord("a") + int(x) - 1) for x in s))
        elif mode == "A1Z26_base9_08":
            if "a" <= ch.lower() <= "z":
                v = ord(ch.lower()) - ord("a")
                s = to_base9(v)
                res.append("".join(chr(ord("a") + int(x)) for x in s))
    return "".join(res)


def hist_pct(s: str) -> list[float]:
    c = Counter(s)
    n = max(1, len(s))
    return [100.0 * c.get(chr(ord("a") + i), 0) / n for i in range(9)]


def cosine_sim(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


# English letter frequencies (approx)
ENG_BASE = (
    "the quick brown fox jumps over the lazy dog and in the shadow of the matrix "
    "causality is the only real truth follow the white rabbit to the next phase "
    "private key belongs to half and better half before archi choice this password "
) * 15


def build_control_corpora() -> dict[str, str]:
    import random

    rng = random.Random(42)
    hex_chars = "0123456789abcdef"
    HEX_CHARS = "0123456789ABCDEF"
    b64_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    return {
        "ENG_UPPER": ENG_BASE.upper(),
        "ENG_lower": ENG_BASE.lower(),
        "HEX_lower": "".join(rng.choice(hex_chars) for _ in range(2000)),
        "HEX_UPPER": "".join(rng.choice(HEX_CHARS) for _ in range(2000)),
        "Base64": "".join(rng.choice(b64_chars) for _ in range(2000)),
    }


def viterbi_decode(seq: str, code_map: dict[str, list[str]], char_score_fn) -> tuple[float, str]:
    n = len(seq)
    dp = [(-1e18, -1, "") for _ in range(n + 1)]
    dp[0] = (0.0, -1, "")
    lens = sorted({len(k) for k in code_map.keys()})
    for i in range(n):
        if dp[i][0] < -1e17:
            continue
        cur_score = dp[i][0]
        for L in lens:
            if i + L > n:
                continue
            sub = seq[i : i + L]
            opts = code_map.get(sub)
            if not opts:
                continue
            best_ch = max(opts, key=char_score_fn)
            sc = cur_score + char_score_fn(best_ch)
            if sc > dp[i + L][0]:
                dp[i + L] = (sc, i, best_ch)
    if dp[n][0] < -1e17:
        return -1e18, ""
    out = []
    idx = n
    while idx > 0:
        _, prev, ch = dp[idx]
        out.append(ch)
        idx = prev
    return dp[n][0], "".join(reversed(out))


def build_code_maps() -> dict[str, dict[str, list[str]]]:
    maps: dict[str, dict[str, list[str]]] = {}

    # 1. ASCII_dec_no0 (a=1..9) and (a=0..8 -> shifted? wait: 1..9 is a..i)
    m_dec_19: dict[str, list[str]] = defaultdict(list)
    for o in range(32, 127):
        s = str(o).replace("0", "")
        k = "".join(chr(ord("a") + int(x) - 1) for x in s)
        m_dec_19[k].append(chr(o))
    maps["ASCII_dec_no0(a=1..9)"] = dict(m_dec_19)

    # 2. ASCII_base9 (a=0..8)
    m_b9_08: dict[str, list[str]] = defaultdict(list)
    for o in range(32, 127):
        s = to_base9(o)
        k = "".join(chr(ord("a") + int(x)) for x in s)
        m_b9_08[k].append(chr(o))
    maps["ASCII_base9(a=0..8)"] = dict(m_b9_08)

    # 3. ASCII_base9_bij (a=1..9)
    m_b9_bij: dict[str, list[str]] = defaultdict(list)
    for o in range(32, 127):
        s = to_bijective_base9(o)
        k = "".join(chr(ord("a") + int(x) - 1) for x in s)
        m_b9_bij[k].append(chr(o))
    maps["ASCII_base9_bij(a=1..9)"] = dict(m_b9_bij)

    # 4. A1Z26_dec_no0 (a=1..9)
    m_a1z_19: dict[str, list[str]] = defaultdict(list)
    for idx in range(1, 27):
        s = str(idx).replace("0", "")
        k = "".join(chr(ord("a") + int(x) - 1) for x in s)
        m_a1z_19[k].append(chr(ord("a") + idx - 1))
    maps["A1Z26_dec_no0(a=1..9)"] = dict(m_a1z_19)

    # 5. A1Z26_base9 (a=0..8)
    m_a1z_b9: dict[str, list[str]] = defaultdict(list)
    for idx in range(26):
        s = to_base9(idx)
        k = "".join(chr(ord("a") + int(x)) for x in s)
        m_a1z_b9[k].append(chr(ord("a") + idx))
    maps["A1Z26_base9(a=0..8)"] = dict(m_a1z_b9)

    return maps


def make_scorers():
    common_eng = set("etaoinshrdlcumwfgypbvkjxqz ")
    hex_l = set("0123456789abcdef")
    b64 = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=")

    def score_eng_lower(c: str) -> float:
        if "a" <= c <= "z" or c == " ":
            return 3.0 if c in "etaoinshrdl " else 2.0
        if "A" <= c <= "Z":
            return 1.2
        if c in "0123456789.,'!?-":
            return 0.5
        return -5.0

    def score_eng_upper(c: str) -> float:
        if "A" <= c <= "Z" or c == " ":
            return 3.0 if c.lower() in "etaoinshrdl " else 2.0
        if "a" <= c <= "z":
            return 0.8
        return -5.0

    def score_hex(c: str) -> float:
        return 3.0 if c in hex_l else -10.0

    def score_b64(c: str) -> float:
        return 2.0 if c in b64 else -10.0

    return {
        "ENG_lower": score_eng_lower,
        "ENG_UPPER": score_eng_upper,
        "HEX_lower": score_hex,
        "Base64": score_b64,
    }


def block2_freq_and_viterbi() -> tuple[str, list[tuple[str, str]]]:
    bloques = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    assert len(dbbi) == 91 and len(faed) == 570

    h_dbbi = hist_pct(dbbi)
    h_faed = hist_pct(faed)

    out = [
        "=== BLOQUE 2: HUELLA DACTILAR DE FRECUENCIAS Y DECODIFICACIÓN VITERBI ===",
        "",
        "--- 2.1 Comparación de histogramas `a..i` (%) ---",
        f"dbbi (91) : {dict(sorted(Counter(dbbi).items()))}",
        f"faed (570): {dict(sorted(Counter(faed).items()))}",
        "",
        "| Esquema | Corpus | a% | b% | c% | d% | e% | f% | g% | h% | i% | cos(dbbi) | cos(faed) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| **REAL** | **dbbi (91)** | " + " | ".join(f"{x:.1f}" for x in h_dbbi) + " | 1.000 | — |",
        f"| **REAL** | **faed (570)** | " + " | ".join(f"{x:.1f}" for x in h_faed) + " | — | 1.000 |",
    ]

    corpora = build_control_corpora()
    modes = [
        "ASCII_dec_no0",
        "ASCII_oct_no0",
        "ASCII_base9_08",
        "ASCII_base9_bij",
        "A1Z26_dec_no0",
        "A1Z26_base9_08",
    ]
    for mode in modes:
        for cname, ctxt in corpora.items():
            if mode.startswith("A1Z26") and cname not in ("ENG_UPPER", "ENG_lower"):
                continue
            enc = enc_corpus(ctxt, mode)
            if not enc:
                continue
            hp = hist_pct(enc)
            cd = cosine_sim(hp, h_dbbi)
            cf = cosine_sim(hp, h_faed)
            out.append(
                f"| `{mode}` | {cname} | "
                + " | ".join(f"{x:.1f}" for x in hp)
                + f" | {cd:.3f} | {cf:.3f} |"
            )

    out.append("")
    out.append("--- 2.2 Decodificación Viterbi / DP de `dbbi` (91) y `faed` (570) ---")
    cmaps = build_code_maps()
    scorers = make_scorers()
    decoded_candidates: list[tuple[str, str]] = []

    for bname, bstr in [("dbbi", dbbi), ("faed", faed)]:
        for rev_lbl, seq in [("fwd", bstr), ("rev", bstr[::-1])]:
            for mname, cmap in cmaps.items():
                for sname, sfn in scorers.items():
                    if mname.startswith("A1Z26") and sname in ("HEX_lower", "Base64"):
                        continue
                    sc, txt = viterbi_decode(seq, cmap, sfn)
                    if not txt or sc < 0:
                        continue
                    lbl = f"{bname}_{rev_lbl}_{mname}_{sname}"
                    decoded_candidates.append((lbl, txt))
                    preview = txt if len(txt) <= 95 else txt[:92] + "..."
                    out.append(f"- `{lbl}` (len={len(txt)}, sc={sc:.1f}): `{preview}`")

    return "\n".join(out), decoded_candidates


def block3_oracle_and_fast_cbc(decoded_candidates: list[tuple[str, str]]) -> str:
    pos = run_positive_controls()
    candados = cargar_4_candados(BASE_DIR)

    # 1. Standard EVP pool
    key_map: dict[str, str] = {}

    def reg(lbl: str, s: str):
        for kind, v in [
            ("raw", s),
            ("sha256", hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest()),
            ("dsha256", hashlib.sha256(hashlib.sha256(s.encode("utf-8", errors="ignore")).hexdigest().encode("ascii")).hexdigest()),
        ]:
            key_map.setdefault(v, f"{lbl}[{kind}]")

    for lbl, txt in decoded_candidates:
        reg(lbl, txt)
        reg(lbl + "_strip", txt.strip())
        # Also test #8446 slot with ciaobellao / lastwordsbeforearchichoice
        for tail in ("ciaobellao", "lastwordsbeforearchichoice"):
            reg(f"8446_{lbl}_{tail}", f"{txt}{tail}")

    unique_keys = list(key_map.keys())
    evals = 0
    valid_pads = 0
    hits = []

    for cname, raw_blob in candados.items():
        salt = raw_blob[8:16]
        ct = raw_blob[16:]
        for kstr in unique_keys:
            kb = kstr.encode("utf-8")
            for md in ("sha256", "md5"):
                evals += 1
                k, iv = openssl_kdf(kb, salt, md=md)
                pt = unpad_pkcs7(decrypt_aes_cbc(ct, k, iv))
                if pt is not None:
                    valid_pads += 1
                    res = evaluar_candidato_aes(raw_blob, kb, md=md)
                    if res is not None:
                        hits.append((cname, md, key_map[kstr], res))

    # 2. 1000x Fast Last-Block CBC check (raw 32-byte keys directly: P_N = AES_DEC_K(C_N) ^ C_{N-1})
    raw32_pool: dict[bytes, str] = {}
    for lbl, txt in decoded_candidates:
        b = txt.encode("utf-8", errors="ignore")
        raw32_pool.setdefault(hashlib.sha256(b).digest(), f"sha256({lbl})")
        if len(b) == 32:
            raw32_pool.setdefault(b, f"raw32({lbl})")
        if len(b) == 64:
            try:
                raw32_pool.setdefault(bytes.fromhex(txt), f"hex32({lbl})")
            except ValueError:
                pass

    cbc_fast_evals = 0
    cbc_fast_pads = 0
    cbc_fast_ascii = []
    for cname, raw_blob in candados.items():
        ct = raw_blob[16:]
        if len(ct) < 32:
            continue
        c_prev = ct[-32:-16]
        c_last = ct[-16:]
        for k32, klbl in raw32_pool.items():
            cbc_fast_evals += 1
            dec_last = AES.new(k32, AES.MODE_ECB).decrypt(c_last)
            p_last = bytes(a ^ b for a, b in zip(dec_last, c_prev))
            pad_len = p_last[-1]
            if 1 <= pad_len <= 16 and p_last[-pad_len:] == bytes([pad_len]) * pad_len:
                cbc_fast_pads += 1
                body = p_last[:-pad_len]
                if body and all(32 <= x <= 126 or x in (9, 10, 13) for x in body):
                    cbc_fast_ascii.append((cname, klbl, body))

    out = [
        "=== BLOQUE 3: EVALUACIÓN EN `gsmg_oracle.py` + CHEQUEO RÁPIDO ÚLTIMO BLOQUE CBC ===",
        "Controles positivos:",
        *pos,
        f"- Cadenas reconstruidas únicas (Bloque 2): {len(decoded_candidates)}",
        f"- Claves EVP únicas: {len(unique_keys):,} | Evaluaciones EVP: {evals:,}",
        f"- Paddings PKCS#7 válidos (EVP): {valid_pads} (esperado azar ~{evals / 256:.1f})",
        f"- Hits EVP del Oráculo: {len(hits)}",
        f"- Claves crudas 32B (Fast Last-Block CBC): {len(raw32_pool):,} | Evaluaciones: {cbc_fast_evals:,}",
        f"- Paddings válidos (Fast CBC): {cbc_fast_pads} (esperado azar ~{cbc_fast_evals / 256:.1f}) | ASCII en último bloque: {len(cbc_fast_ascii)}",
    ]
    for h in hits:
        out.append(f"  [HIT EVP] {h}")
    for a in cbc_fast_ascii:
        out.append(f"  [FAST CBC ASCII] {a}")
    return "\n".join(out)


def main():
    t0 = time.perf_counter()
    b1 = block1_dump_hj_files()
    b2, decoded_candidates = block2_freq_and_viterbi()
    b3 = block3_oracle_and_fast_cbc(decoded_candidates)

    full = "\n\n".join([b1, b2, b3, f"(Completado en {time.perf_counter() - t0:.2f}s)"])
    out_md = BASE_DIR / "HJ_PHASES_INSIGHTS_Y_LISTAS_DBBI_FAED.md"
    out_md.write_text(full, encoding="utf-8")

    # Print Bloque 2 and Bloque 3 completely to stdout, plus summary of Bloque 1
    print("\n\n".join([b2, b3]))
    print(f"\n[OK] Escrito {out_md} ({len(full):,} chars, incl. volcado íntegro de los 5 archivos hj_*)")


if __name__ == "__main__":
    main()
