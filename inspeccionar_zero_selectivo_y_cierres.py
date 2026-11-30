#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXP 647:
- BLOQUE 1: Volcado íntegro de los 3 documentos de balance (EL_CAMINO_DEL_AUTOR_VS_NUESTRAS_CONJETURAS.md,
  INFORME_FINAL_ENDGAME_GSMG.md, PANORAMA_CERRADO_Y_ABIERTO.md) y sección EXP 586–589 de TRAMO_FINAL_MAPA_EXP548_631.md.
- BLOQUE 2: Prueba de la Intersección de Zero-Out Selectivo (Letra con Exceso T) ∩ (Máscara de Posición M)
  sobre dbbi (91), faed (570) y S661 = dbbi + faed (661).
- BLOQUE 3: Evaluación en gsmg_oracle.py (EVP sha256/md5 + Fast Last-Block CBC) contra los 4 candados.
"""
from __future__ import annotations

import base64
import hashlib
import json
import time
from collections import Counter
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
CANON_MSL = "6108766549978798108108736759668"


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


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def block1_dump_reports() -> str:
    docs = [
        "EL_CAMINO_DEL_AUTOR_VS_NUESTRAS_CONJETURAS.md",
        "INFORME_FINAL_ENDGAME_GSMG.md",
        "PANORAMA_CERRADO_Y_ABIERTO.md",
    ]
    out = ["=== BLOQUE 1: DOCUMENTOS DE BALANCE Y SECCIÓN `EXP 586–589` ==="]
    for fn in docs:
        p = BASE_DIR / fn
        txt = p.read_text(encoding="utf-8", errors="replace")
        out.append(f"\n--- ARCHIVO: `{fn}` ({p.stat().st_size:,} bytes) ---")
        out.append(txt.rstrip())

    tramo_lines = (BASE_DIR / "TRAMO_FINAL_MAPA_EXP548_631.md").read_text(
        encoding="utf-8", errors="replace"
    ).splitlines()
    # Lines 1074..1415 (1-based) cover EXP 586 through EXP 589
    exp586_block = "\n".join(tramo_lines[1073:1415])
    out.append("\n--- SECCIÓN `EXP 586`–`EXP 589` (`TRAMO_FINAL_MAPA_EXP548_631.md` L1074–L1415) ---")
    out.append(exp586_block)
    return "\n".join(out)


def int_to_bytes_be(val: int) -> bytes:
    if val == 0:
        return b"\x00"
    blen = (val.bit_length() + 7) // 8
    return val.to_bytes(blen, "big")


def ascii_metrics(b: bytes) -> tuple[int, float, int, str]:
    if not b:
        return 0, 0.0, 0, ""
    printable = sum(1 for x in b if 32 <= x <= 126)
    max_run = 0
    cur = 0
    for x in b:
        if 32 <= x <= 126:
            cur += 1
            if cur > max_run:
                max_run = cur
        else:
            cur = 0
    vis = "".join(chr(x) if 32 <= x <= 126 else "." for x in b[:36])
    return len(b), 100.0 * printable / len(b), max_run, vis


def chi2_base10(dec_s: str) -> float:
    n = len(dec_s)
    exp = n / 10.0
    c = Counter(dec_s)
    return sum(((c.get(str(d), 0) - exp) ** 2) / exp for d in range(10))


def build_masks(name: str, s: str, abba1: str) -> dict[str, set[int]]:
    n = len(s)
    masks: dict[str, set[int]] = {
        "prime_0b": {k for k in range(n) if is_prime(k)},
        "comp_0b": {k for k in range(n) if not is_prime(k)},
        "prime_1b": {k for k in range(n) if is_prime(k + 1)},
        "comp_1b": {k for k in range(n) if not is_prime(k + 1)},
        "double_1st": {k for k in range(n - 1) if s[k] == s[k + 1]},
        "double_2nd": {k for k in range(1, n) if s[k] == s[k - 1]},
    }
    if name == "dbbi":
        masks["abba1_first91_b"] = {k for k in range(n) if abba1[k] == "b"}
        masks["abba1_first91_a"] = {k for k in range(n) if abba1[k] == "a"}
        masks["abba1_last91_b"] = {k for k in range(n) if abba1[len(abba1) - n + k] == "b"}
        masks["abba1_last91_a"] = {k for k in range(n) if abba1[len(abba1) - n + k] == "a"}
        masks["walls_C00_04_06_10"] = {k for k in range(n) if (k % 13) in {0, 4, 6, 10}}
        masks["non_walls"] = {k for k in range(n) if (k % 13) not in {0, 4, 6, 10}}
        masks["followed_ef"] = {k for k in range(n - 1) if s[k + 1] in {"e", "f"}}
        masks["not_followed_ef"] = {k for k in range(n) if not (k + 1 < n and s[k + 1] in {"e", "f"})}
    elif name == "faed":
        masks["followed_ef"] = {k for k in range(n - 1) if s[k + 1] in {"e", "f"}}
        masks["followed_gi"] = {k for k in range(n - 1) if s[k + 1] in {"g", "i"}}
    return masks


def block2_selective_zero_out() -> tuple[str, list[tuple[str, str, bytes]]]:
    bloques = json.loads((BASE_DIR / "bloques_salphaseion.json").read_text(encoding="utf-8"))
    dbbi = bloques["dbbi"]
    faed = bloques["faed"]
    abba1 = bloques["abba1"]
    s661 = dbbi + faed
    assert len(dbbi) == 91 and len(faed) == 570 and len(abba1) == 104 and len(s661) == 661

    # Verify exact wall & be/bf counts in dbbi
    b_in_walls = sum(1 for k, ch in enumerate(dbbi) if ch == "b" and (k % 13) in {0, 4, 6, 10})
    b_out_walls = sum(1 for k, ch in enumerate(dbbi) if ch == "b" and (k % 13) not in {0, 4, 6, 10})
    b_before_ef = sum(1 for k in range(len(dbbi) - 1) if dbbi[k] == "b" and dbbi[k + 1] in {"e", "f"})
    primes_661 = sum(1 for k in range(1, 662) if is_prime(k))

    out = [
        "=== BLOQUE 2: ZERO-OUT SELECTIVO `(Letra con Exceso T) ∩ (Máscara M)` ===",
        f"Verificación conteos `dbbi` (91): total 'b'={dbbi.count('b')} | en muros C00/C04/C06/C10={b_in_walls} | fuera muros={b_out_walls} | 'b' seguida de e/f={b_before_ef}",
        f"Verificación `S661` (661): primos en 1..661 = {primes_661} (π(661)=121)",
        "",
        "| Bloque | T | Máscara M | #0s | χ²(B10) | Rem(T) | Modo | LenB | Impr% | Racha | Hex(12B) | ASCII(36B) |",
        "|---|---|---|---:|---:|---|---|---:|---:|---:|---|---|",
    ]

    configs = [
        ("dbbi", dbbi, [
            ("b", {"b"}),
            ("e", {"e"}),
            ("be", {"b", "e"}),
            ("bceg", {"b", "c", "e", "g"}),
        ]),
        ("faed", faed, [
            ("g", {"g"}),
            ("i", {"i"}),
            ("e", {"e"}),
            ("gi", {"g", "i"}),
            ("ge", {"g", "e"}),
            ("gie", {"g", "i", "e"}),
            ("bceg", {"b", "c", "e", "g"}),
        ]),
        ("S661", s661, [
            ("beg", {"b", "e", "g"}),
            ("begi", {"b", "e", "g", "i"}),
            ("g", {"g"}),
            ("b", {"b"}),
            ("bceg", {"b", "c", "e", "g"}),
        ]),
    ]

    # Collect (label, dec_or_b9_str, raw_bytes) for oracle
    oracle_items: list[tuple[str, str, bytes]] = []
    best_chi2_rows = []
    best_racha_rows = []

    for bname, bstr, t_list in configs:
        masks = build_masks(bname, bstr, abba1)
        for tname, tset in t_list:
            for mname, mset in masks.items():
                # Build Base-10 (a=1..i=9, marked -> '0')
                dec10 = "".join(
                    "0" if (ch in tset and k in mset) else str(ord(ch) - ord("a") + 1)
                    for k, ch in enumerate(bstr)
                )
                n_zeros = dec10.count("0")
                if n_zeros == 0:
                    continue
                chi2 = chi2_base10(dec10)
                rem_t = ",".join(
                    f"{c}:{dec10.count(str(ord(c)-ord('a')+1))}" for c in sorted(tset)
                )

                # Base-9 (a=0..i=8, marked -> '0')
                b9_08 = "".join(
                    "0" if (ch in tset and k in mset) else str(ord(ch) - ord("a"))
                    for k, ch in enumerate(bstr)
                )

                variants = [
                    ("B10_fwd", dec10, int_to_bytes_be(int(dec10, 10))),
                    ("B10_rev", dec10[::-1], int_to_bytes_be(int(dec10[::-1], 10))),
                    ("B9_08_fwd", b9_08, int_to_bytes_be(int(b9_08, 9))),
                    ("B9_08_rev", b9_08[::-1], int_to_bytes_be(int(b9_08[::-1], 9))),
                ]

                for vname, s_num, raw_b in variants:
                    blen, impr, racha, vis = ascii_metrics(raw_b)
                    lbl = f"{bname}_T{tname}_M{mname}_{vname}"
                    oracle_items.append((lbl, s_num, raw_b))
                    row = (
                        f"| `{bname}` | `{tname}` | `{mname}` | {n_zeros} | {chi2:.1f} | `{rem_t}` | "
                        f"`{vname}` | {blen} | {impr:.1f}% | {racha} | `{raw_b[:12].hex()}` | `{vis}` |"
                    )
                    # Record full B10_fwd in main table, and any variant with racha >= 5
                    if vname == "B10_fwd" or racha >= 5:
                        out.append(row)
                    if vname == "B10_fwd":
                        best_chi2_rows.append((chi2, bname, tname, mname, n_zeros, rem_t, blen, impr, racha, vis))
                    best_racha_rows.append((racha, impr, lbl, blen, raw_b[:16].hex(), vis))

    best_chi2_rows.sort(key=lambda x: x[0])
    best_racha_rows.sort(key=lambda x: (-x[0], -x[1]))

    out.append("")
    out.append("--- TOP 15 MEJOR UNIFORMIDAD BASE-10 (menor χ² contra N/10) ---")
    for r in best_chi2_rows[:15]:
        chi2, bname, tname, mname, nz, rem_t, blen, impr, racha, vis = r
        out.append(
            f"- `{bname}` T=`{tname}` M=`{mname}`: χ²={chi2:.2f}, #0s={nz}, rem=({rem_t}), {blen}B, impr={impr:.1f}%, racha={racha}, ASCII=`{vis}`"
        )

    out.append("")
    out.append("--- TOP 15 MAYOR RACHA ASCII IMPRIMIBLE (entre todas las variantes B10/B9) ---")
    for r in best_racha_rows[:15]:
        racha, impr, lbl, blen, hx, vis = r
        out.append(f"- `{lbl}`: racha={racha}, impr={impr:.1f}%, {blen}B, hex=`{hx}`, ASCII=`{vis}`")

    return "\n".join(out), oracle_items


def block3_oracle_eval(oracle_items: list[tuple[str, str, bytes]]) -> str:
    pos = run_positive_controls()
    candados = cargar_4_candados(BASE_DIR)

    # Register unique passphrases (bytes)
    key_map: dict[bytes, str] = {}
    raw32_pool: dict[bytes, str] = {}

    def reg_bytes(lbl: str, b: bytes):
        if not b:
            return
        h1_hex = hashlib.sha256(b).hexdigest().encode("ascii")
        h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
        key_map.setdefault(b, f"{lbl}[raw]")
        key_map.setdefault(h1_hex, f"{lbl}[sha256]")
        key_map.setdefault(h2_hex, f"{lbl}[dsha256]")
        raw32_pool.setdefault(hashlib.sha256(b).digest(), f"sha256d({lbl})")
        if len(b) == 32:
            raw32_pool.setdefault(b, f"raw32({lbl})")

    for lbl, s_num, raw_b in oracle_items:
        # 1. Decimal/Base-9 string directly
        sb = s_num.encode("ascii")
        reg_bytes(f"{lbl}_str", sb)
        # 2. Hex string of decoded integer
        hb = raw_b.hex().encode("ascii")
        reg_bytes(f"{lbl}_hex", hb)
        # 3. Raw decoded bytes (only if <= 512 bytes)
        if len(raw_b) <= 512:
            reg_bytes(f"{lbl}_bytes", raw_b)
        # 4. #8446 recipe combinations for dbbi/faed B10_fwd (top structured candidates)
        if lbl.endswith("_B10_fwd") and (lbl.startswith("dbbi_") or lbl.startswith("faed_")):
            for tail in ("ciaobellao", "lastwordsbeforearchichoice"):
                reg_bytes(f"8446_{lbl}_{tail}", f"{CANON_MSL}{s_num}{tail}".encode("ascii"))

    unique_keys = list(key_map.keys())
    evals = 0
    valid_pads = 0
    hits = []

    for cname, raw_blob in candados.items():
        salt = raw_blob[8:16]
        ct = raw_blob[16:]
        for kb in unique_keys:
            for md in ("sha256", "md5"):
                evals += 1
                k, iv = openssl_kdf(kb, salt, md=md)
                pt = unpad_pkcs7(decrypt_aes_cbc(ct, k, iv))
                if pt is not None:
                    valid_pads += 1
                    res = evaluar_candidato_aes(raw_blob, kb, md=md)
                    if res is not None:
                        hits.append((cname, md, key_map[kb], res))

    # Fast Last-Block CBC check on raw32_pool
    cbc_evals = 0
    cbc_pads = 0
    cbc_ascii = []
    for cname, raw_blob in candados.items():
        ct = raw_blob[16:]
        if len(ct) < 32:
            continue
        c_prev, c_last = ct[-32:-16], ct[-16:]
        for k32, klbl in raw32_pool.items():
            cbc_evals += 1
            dec_last = AES.new(k32, AES.MODE_ECB).decrypt(c_last)
            p_last = bytes(a ^ b for a, b in zip(dec_last, c_prev))
            pad_len = p_last[-1]
            if 1 <= pad_len <= 16 and p_last[-pad_len:] == bytes([pad_len]) * pad_len:
                cbc_pads += 1
                body = p_last[:-pad_len]
                if body and all(32 <= x <= 126 or x in (9, 10, 13) for x in body):
                    cbc_ascii.append((cname, klbl, body))

    out = [
        "=== BLOQUE 3: EVALUACIÓN EN `gsmg_oracle.py` + FAST LAST-BLOCK CBC ===",
        "Controles positivos:",
        *pos,
        f"- Variantes generadas en Bloque 2: {len(oracle_items):,}",
        f"- Claves EVP únicas: {len(unique_keys):,} | Evaluaciones EVP (4 candados × 2 KDFs): {evals:,}",
        f"- Paddings PKCS#7 válidos (EVP): {valid_pads} (esperado azar ~{evals / 256:.1f})",
        f"- Hits EVP del Oráculo: {len(hits)}",
        f"- Claves crudas 32B (Fast Last-Block CBC): {len(raw32_pool):,} | Evaluaciones: {cbc_evals:,}",
        f"- Paddings válidos (Fast CBC): {cbc_pads} (esperado azar ~{cbc_evals / 256:.1f}) | ASCII último bloque: {len(cbc_ascii)}",
    ]
    for h in hits:
        out.append(f"  [HIT EVP] {h}")
    for a in cbc_ascii[:10]:
        out.append(f"  [FAST CBC ASCII] {a}")
    return "\n".join(out)


def main():
    t0 = time.perf_counter()
    b1 = block1_dump_reports()
    b2, oracle_items = block2_selective_zero_out()
    b3 = block3_oracle_eval(oracle_items)

    full = "\n\n".join([b1, b2, b3, f"(Completado en {time.perf_counter() - t0:.2f}s)"])
    out_md = BASE_DIR / "INSPECCION_ZERO_SELECTIVO_Y_CIERRES.md"
    out_md.write_text(full, encoding="utf-8")

    # Print Bloque 2 and Bloque 3 completely to stdout, and notify full dump in MD
    print("\n\n".join([b2, b3]))
    print(f"\n[OK] Escrito {out_md} ({len(full):,} chars, incl. Bloque 1 completo)")


if __name__ == "__main__":
    main()
