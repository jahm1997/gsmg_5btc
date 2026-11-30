#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
volcar_s4_s98_y_microstep_127.py (EXP 641)
------------------------------------------
Genera CUERPO_WALKTHROUGH_S4_S98_Y_MICROSTEP127.md e imprime en consola:
  BLOQUE 1: Cuerpo §4 a §9.8 de WALKTHROUGH_SECCIONES_4_A_9.md (L1..L702, antes del Apendice)
            y salida en consola de §9.1 a §9.8 completas.
  BLOQUE 2: El "Micropaso" de 2024-11-29 (DEL = ASCII 127 borrando 1 caracter, \x7f, '0',
            y anexando ultimo digito de pi: 3, 7, 89, 191, 193) en gsmg_oracle.py.
  BLOQUE 3: ASCII 127 (0x7f = 1111111_2) como mascara de 7 bits sobre abba1, abba2, agda, cfob,
            EBCDIC Fase 3.2 y dbbi (91 bits = 13 x 7 ASCII 7-bit por filas y columnas).
"""

from __future__ import annotations

import base64
import hashlib
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402

SALPH_ENTRY_PREIMAGE = "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
SALPH_ENTRY_HASH = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"


def run_positive_controls() -> list[str]:
    out = []
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", PHASE32_ANS, 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = hashlib.sha256(pw.encode()).hexdigest().encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        out.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return out


def build_block1() -> tuple[str, str]:
    lines = (BASE_DIR / "WALKTHROUGH_SECCIONES_4_A_9.md").read_text(encoding="utf-8").splitlines()
    app_idx = next(i for i, l in enumerate(lines) if "## Appendix" in l and i > 100)
    s91_idx = next(i for i, l in enumerate(lines) if l.strip().startswith("### 9.1 ") and i > 100)
    full_body = "\n".join(lines[:app_idx])
    s91_98 = "\n".join(lines[s91_idx:app_idx])
    return full_body, s91_98


def build_block2_microstep() -> tuple[str, list[str]]:
    bases = [
        # Recetas 3 y 4 ingredientes #8446
        "4794846108766549978798108108736759668ciaobellao",
        "4794846108766549978798108108736759668lastwordsbeforearchichoice",
        "4794846108766549978798108108736759668ciaobellaoyinyang",
        "4794846108766549978798108108736759668ciaobellao8686",
        "4796108766549978798108108736759668ciaobellaoyinyang",
        "4846108766549978798108108736759668ciaobellaoyinyang",
        "9636108766549978798108108736759668ciaobellaoyinyang",
        "23576108766549978798108108736759668ciaobellaoyinyang",
        "479484matrixsumlistlastwordsbeforearchichoiceyinyang",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        # SalPhaseIon y Fase 3.2
        "thispassword",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand",
        "shabefanstoo",
        "enterthispassword",
        SALPH_ENTRY_PREIMAGE,
        SALPH_ENTRY_HASH,
        PHASE32_ANS,
        "THEMATRIXHASYOU",
        M91,
        "FUBCDORACLETHINGKYMVPS",
    ]

    cands_b: set[bytes] = set()
    pi_last = ["3", "7", "89", "191", "193"]

    def add_both(b: bytes):
        cands_b.add(b)
        cands_b.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    for s in bases:
        b = s.encode("utf-8")
        add_both(b)
        # 1. DEL (borrar 1 solo caracter en posicion i) + reemplazo por \x7f y '0'
        for i in range(len(b)):
            add_both(b[:i] + b[i + 1:])
            add_both(b[:i] + b"\x7f" + b[i + 1:])
            add_both(b[:i] + b"0" + b[i + 1:])
        # 2. Anexar / prefijar ultimo numero de pi
        for p in pi_last:
            pb = p.encode("ascii")
            add_both(b + pb)
            add_both(pb + b)

    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)
    ctrl_lines = run_positive_controls()

    evals = 0
    hits = []
    valid_pads = 0
    for fn, raw_blob in targets.items():
        salt = raw_blob[8:16]
        ct_enc = raw_blob[16:]
        for pw in cands_b:
            for md in ("sha256", "md5"):
                evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(raw_blob, pw, md=md)
                if res:
                    hits.append((fn, md, pw[:64], res))
                k, iv = gsmg_oracle.openssl_kdf(pw, salt, md=md)
                pt_up = gsmg_oracle.unpad_pkcs7(gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv))
                if pt_up is not None:
                    valid_pads += 1

    lines = [
        "### BLOQUE 2: MICROPASO `2024-11-29` (`DEL` 1 CARÁCTER / `\\x7f` / `'0'` + ÚLTIMO NÚMERO DE PI)\n",
        *ctrl_lines,
        f"- **Semillas base:** `{len(bases)}` | **Claves únicas (`raw` + `sha256_hex`):** `{len(cands_b):,}`",
        f"- **Evaluaciones totales (4 candados × 2 KDFs):** `{evals:,}`",
        f"- **Paddings PKCS#7 válidos:** `{valid_pads}` (esperado por azar `~{evals / 256:.1f}`)",
        f"- **Hits del Oráculo (`>=24` ASCII / EBCDIC / secp256k1 / baja entropía):** **{len(hits)}**",
    ]
    for h in hits:
        lines.append(f"  - **[HIT]** {h}")
    return "\n".join(lines) + "\n", hits


def build_block3_xor127() -> str:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]

    out = [
        "### BLOQUE 3: `ASCII 127` (`0x7f`) COMO MÁSCARA DE 7 BITS\n",
        "**a) `byte ^ 0x7f` y `(127 - byte)` sobre los tokens conocidos:**\n",
        "| Token | Original | `byte ^ 0x7f` (ASCII) | `127 - byte` (ASCII) |",
        "|---|---|---|---|",
    ]

    def asc_p(bs: bytes) -> str:
        return "".join(chr(x) if 32 <= x <= 126 else "." for x in bs)

    for lbl, s in (
        ("`abba1`", "matrixsumlist"),
        ("`abba2`", "enter"),
        ("`agda`", "lastwordsbeforearchichoice"),
        ("`cfob`", "thispassword"),
    ):
        b = s.encode("ascii")
        x7f = bytes((c ^ 0x7F) & 0x7F for c in b)
        sub7f = bytes((127 - c) & 0x7F for c in b)
        out.append(f"| {lbl} | `{s}` | `{asc_p(x7f)}` (`{x7f.hex()}`) | `{asc_p(sub7f)}` (`{sub7f.hex()}`) |")

    # Bloque EBCDIC de Fase 3.2 (primeros 64 bytes)
    ct_p32 = base64.b64decode(b"".join((BASE_DIR / "ct_phase32.txt").read_bytes().split()))
    k32, iv32 = gsmg_oracle.openssl_kdf(hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode(), ct_p32[8:16], "sha256")
    pt32 = gsmg_oracle.unpad_pkcs7(gsmg_oracle.decrypt_aes_cbc(ct_p32[16:], k32, iv32))
    eb_blk = pt32[447:447 + 64]
    out.append(f"| `P32_EBCDIC[:64]` | `{eb_blk[:24].hex()}...` | `{asc_p(bytes((c ^ 0x7F) & 0x7F for c in eb_blk))}` | `{asc_p(bytes((127 - c) & 0x7F for c in eb_blk))}` |\n")

    # b) dbbi (91 chars) como 91 bits = 13 x 7 ASCII 7-bit (filas y columnas)
    out.append("**b) `dbbi` (`91 = 13 × 7` bits → 13 caracteres ASCII 7-bit):**\n")
    out.append("| Partición binaria (`1` = ...) | Orden | 13 chars 7-bit (MSB) | `XOR 127` (`0x7f`) | 13 chars 7-bit (LSB) |")
    out.append("|---|---|---|---|---|")

    rows7 = [dbbi[r * 13:(r + 1) * 13] for r in range(7)]
    by_row = dbbi
    by_col = "".join(rows7[r][c] for c in range(13) for r in range(7))

    parts = {
        "b -> 1": lambda ch: "1" if ch == "b" else "0",
        "e -> 1": lambda ch: "1" if ch == "e" else "0",
        "b/e -> 1": lambda ch: "1" if ch in ("b", "e") else "0",
        "primos {b,c,e,g} -> 1": lambda ch: "1" if ch in ("b", "c", "e", "g") else "0",
        "paridad (1..9)%2": lambda ch: "1" if ((ord(ch) - 96) % 2 == 1) else "0",
    }

    def bits_to_7bit(bits: str, lsb: bool = False) -> bytes:
        res = []
        for i in range(0, 91, 7):
            chunk = bits[i:i + 7]
            if lsb:
                chunk = chunk[::-1]
            res.append(int(chunk, 2))
        return bytes(res)

    for pname, fn in parts.items():
        for oname, stream in (("filas", by_row), ("cols", by_col)):
            bits = "".join(fn(c) for c in stream)
            msb = bits_to_7bit(bits, lsb=False)
            lsb = bits_to_7bit(bits, lsb=True)
            msb_inv = bytes(x ^ 0x7F for x in msb)
            out.append(f"| `{pname}` | {oname} | `{asc_p(msb)}` | `{asc_p(msb_inv)}` | `{asc_p(lsb)}` |")

    return "\n".join(out) + "\n"


def main() -> None:
    t0 = time.time()
    full_body, s91_98 = build_block1()
    b2_txt, _ = build_block2_microstep()
    b3_txt = build_block3_xor127()

    md_doc = (
        "# CUERPO WALKTHROUGH `§4`–`§9.8` Y MICROPASO `ASCII 127` (`EXP 641`)\n\n"
        "## BLOQUE 1: CUERPO `§4` A `§9.8` DE `WALKTHROUGH_SECCIONES_4_A_9.md`\n\n"
        + full_body
        + "\n---\n\n"
        + b2_txt
        + "\n---\n\n"
        + b3_txt
        + f"\n*(Completado en {time.time() - t0:.2f}s)*\n"
    )

    out_path = BASE_DIR / "CUERPO_WALKTHROUGH_S4_S98_Y_MICROSTEP127.md"
    out_path.write_text(md_doc, encoding="utf-8")

    # Imprimir en consola §9.1-§9.8 + Bloque 2 + Bloque 3
    print("=" * 80)
    print("BLOQUE 1 (CONSOLA): SECCIONES ### 9.1 A ### 9.8 COMPLETAS")
    print("=" * 80)
    print(s91_98)
    print("\n" + "=" * 80)
    print(b2_txt)
    print("=" * 80)
    print(b3_txt)
    print(f"[OK] Guardado {out_path} ({len(md_doc):,} chars) en {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
