#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inspeccionar_salidas_openssl_y_4por1.py (EXP 638)
-------------------------------------------------
Modo Ejecutor Transparente: imprime en consola y guarda en INSPECCION_OPENSSL_Y_4POR1.md:
  BLOQUE 1: Texto literal integro de §9.4 a §9.8 de hj_docs_WALKTHROUGH.md (L1944-L2103).
  BLOQUE 2: Inventario real del binario openssl en esta maquina y comportamiento 4-por-1.
  BLOQUE 3: Hipotesis "shabefour first" <-> "1 por 1 y 4 por 1" sobre Grupos A, B, C, D,
            mostrando cadenas/hashes generados y TODOS los casos con padding PKCS#7 valido.
  BLOQUE 4: Traduccion directa "1 for 1, 4 for 1" aplicada a dbbi (91) y faed[:150].
"""

from __future__ import annotations

import base64
import hashlib
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import gsmg_oracle  # noqa: E402


def find_openssl() -> str:
    w = shutil.which("openssl")
    if w:
        return w
    for p in (
        r"C:\Program Files\Git\usr\bin\openssl.exe",
        r"C:\Program Files\Git\mingw64\bin\openssl.exe",
    ):
        if Path(p).exists():
            return p
    raise FileNotFoundError("No se encontro openssl.exe")


def run_cmd(args: list[str], input_bytes: bytes | None = None) -> tuple[int, str, str]:
    p = subprocess.run(args, input=input_bytes, capture_output=True)
    return (
        p.returncode,
        p.stdout.decode("utf-8", errors="replace"),
        p.stderr.decode("utf-8", errors="replace"),
    )


def block1_walkthrough() -> str:
    lines = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()
    # L1944 (idx 1943) a L2103 (idx 2103)
    sec = "\n".join(lines[1943:2103])
    return (
        "=" * 80 + "\n"
        "BLOQUE 1: TEXTO LITERAL §9.4 A §9.8 DE hj_docs_WALKTHROUGH.md (L1944–L2103)\n"
        + "=" * 80 + "\n\n" + sec + "\n"
    )


def block2_openssl_bin() -> str:
    ossl = find_openssl()
    out = [
        "=" * 80,
        f"BLOQUE 2: INVENTARIO REAL DE OPENSSL ({ossl}) Y ENTRADAS 4-POR-1",
        "=" * 80,
    ]
    _, s_ver, e_ver = run_cmd([ossl, "version", "-a"])
    out.append("\n--- 2.1 `openssl version -a` ---")
    out.append((s_ver or e_ver).strip())

    _, s_cmds, _ = run_cmd([ossl, "list", "-commands"])
    out.append("\n--- 2.2 `openssl list -commands` ---")
    out.append(s_cmds.strip())

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        f_names = []
        vals = ["primera", "segunda", "tercera", "cuarta"]
        for i, v in enumerate(vals, 1):
            fp = tdp / f"v{i}.txt"
            fp.write_text(v + "\n", encoding="utf-8")
            f_names.append(str(fp))

        # 4 lineas por stdin a openssl dgst -sha256
        _, s_4stdin, _ = run_cmd([ossl, "dgst", "-sha256"], input_bytes=b"primera\nsegunda\ntercera\ncuarta\n")
        out.append("\n--- 2.3 `openssl dgst -sha256` con 4 lineas en stdin ---")
        out.append(s_4stdin.strip())

        # 4 archivos como argumentos a openssl dgst -sha256
        _, s_4args, _ = run_cmd([ossl, "dgst", "-sha256"] + f_names)
        out.append("\n--- 2.4 `openssl dgst -sha256 v1.txt v2.txt v3.txt v4.txt` (4 argumentos -> 4 salidas) ---")
        out.append(s_4args.strip())

        # Probar -pass file:cuatro_lineas.txt en openssl enc
        pw_file = tdp / "cuatro_lineas.txt"
        pw_file.write_text("primera\nsegunda\ntercera\ncuarta\n", encoding="utf-8")
        pt_file = tdp / "plain.txt"
        pt_file.write_text("MENSAJE_DE_PRUEBA_OPENSSL_4LINEAS", encoding="utf-8")
        ct_file = tdp / "ct.bin"

        # Cifrar con -pass file:cuatro_lineas.txt
        run_cmd([ossl, "enc", "-aes-256-cbc", "-md", "sha256", "-salt", "-in", str(pt_file), "-out", str(ct_file), "-pass", f"file:{pw_file}"])
        # Intentar descifrar solo con "primera" vs con las 4 lineas
        rc_1, dec_1, err_1 = run_cmd([ossl, "enc", "-d", "-aes-256-cbc", "-md", "sha256", "-in", str(ct_file), "-pass", "pass:primera"])
        rc_4, dec_4, err_4 = run_cmd([ossl, "enc", "-d", "-aes-256-cbc", "-md", "sha256", "-in", str(ct_file), "-pass", "pass:primera\nsegunda\ntercera\ncuarta"])
        out.append("\n--- 2.5 Prueba real `openssl enc -pass file:cuatro_lineas.txt` ---")
        out.append(f"  Descifrar con `pass:primera` (solo linea 1): rc={rc_1}, salida={dec_1!r}, err={err_1.strip()!r}")
        out.append(f"  Descifrar con las 4 lineas juntas:         rc={rc_4}, salida={dec_4!r}, err={err_4.strip()!r}")
        out.append("  => Conclusion empirica: `openssl -pass file:` lee UNICAMENTE la primera linea hasta `\\n`.")

    return "\n".join(out) + "\n"


def sha256_hex(s: str | bytes) -> str:
    b = s.encode("utf-8") if isinstance(s, str) else s
    return hashlib.sha256(b).hexdigest()


def run_positive_controls() -> list[str]:
    lines = []
    for fname, pw, exp_r in (
        ("ct_phase2.txt", "causality", 648),
        ("ct_phase32.txt", "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple", 447),
    ):
        ct = base64.b64decode(b"".join((BASE_DIR / fname).read_bytes().split()))
        h = sha256_hex(pw).encode("ascii")
        res = gsmg_oracle.evaluar_candidato_aes(ct, h, md="sha256")
        assert res and res["tipo"] == "ASCII_TEXT" and res["racha"] == exp_r
        lines.append(f"  [PASS] {fname}: {res['tipo']} racha={res['racha']}")
    return lines


def block3_4por1(targets: dict[str, bytes]) -> str:
    out = [
        "=" * 80,
        "BLOQUE 3: HIPOTESIS 'shabefour first' <-> '1 POR 1 Y 4 POR 1' (GRUPOS A, B, C, D)",
        "=" * 80,
        "\n[Controles positivos gsmg_oracle.py]",
    ]
    out.extend(run_positive_controls())

    PHASE31_ANS = (
        "causalitySafenetLunaHSM11110"
        "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
        "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
        "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    )
    PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
    M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

    grupos = {
        "Grupo A1 (Fases 0..31)": [
            "theseedisplanted",
            "theflowerblossomsthroughwhatseemstobeaconcretesurface",
            "causality",
            PHASE31_ANS,
        ],
        "Grupo A2 (Fases 0..32 con URL y SALPH_ENTRY)": [
            "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
            "theflowerblossomsthroughwhatseemstobeaconcretesurface",
            "causality",
            PHASE32_ANS,
        ],
        "Grupo B1 (4 palabras de la sopa)": [
            "matrixsumlist",
            "lastwordsbeforearchichoice",
            "thispassword",
            "enter",
        ],
        "Grupo B2 (4 valores sustituidos de la sopa)": [
            "6108766549978798108108736759668",
            "ciaobellao",
            "thispassword",
            "\n",
        ],
        "Grupo C1 (4 piezas Fase 3.2 con M91)": [
            "why",
            "THEMATRIXHASYOU",
            "ciaobellao",
            M91,
        ],
        "Grupo C2 (4 piezas Fase 3.2 con VIC22)": [
            "Why",
            "THEMATRIXHASYOU",
            "ciaobellao",
            "FUBCDORACLETHINGKYMVPS",
        ],
        "Grupo D1 (4 ingredientes #8446)": [
            "479484",
            "6108766549978798108108736759668",
            "ciaobellao",
            "yinyang",
        ],
        "Grupo D2 (4 ingredientes #8446 con 8686)": [
            "479484",
            "6108766549978798108108736759668",
            "ciaobellao",
            "8686",
        ],
    }

    valid_paddings = []
    total_evals = 0

    def test_key(label: str, pw_bytes: bytes):
        nonlocal total_evals
        for fn, raw_blob in targets.items():
            salt = raw_blob[8:16]
            ct_enc = raw_blob[16:]
            for md in ("sha256", "md5"):
                total_evals += 1
                k, iv = gsmg_oracle.openssl_kdf(pw_bytes, salt, md=md)
                pt_np = gsmg_oracle.decrypt_aes_cbc(ct_enc, k, iv)
                pt_up = gsmg_oracle.unpad_pkcs7(pt_np)
                if pt_up is not None:
                    racha = gsmg_oracle.racha_imprimible(pt_up)
                    ratio = sum(1 for b in pt_up if 32 <= b <= 126 or b in (9, 10, 13)) / max(1, len(pt_up))
                    valid_paddings.append((label, fn, md, pw_bytes[:64], len(pt_up), racha, ratio, pt_up))

    # 1. Modo 1 por 1
    out.append("\n--- 3.1 MODO 1 POR 1 (variables individuales -> sha256_hex) ---")
    seen_1x1 = set()
    for gname, vs in grupos.items():
        for i, v in enumerate(vs, 1):
            if v in seen_1x1:
                continue
            seen_1x1.add(v)
            h = sha256_hex(v)
            v_disp = repr(v) if len(v) <= 45 else repr(v[:42] + "...")
            out.append(f"  {v_disp:48s} -> sha256={h}")
            test_key(f"1x1 raw {v_disp}", v.encode("utf-8"))
            test_key(f"1x1 sha {v_disp}", h.encode("ascii"))

    # 2. Modo 4 por 1
    out.append("\n--- 3.2 MODO 4 POR 1 (muestra exacta de claves generadas por grupo) ---")
    for gname, vs in grupos.items():
        v1, v2, v3, v4 = vs
        hs = [sha256_hex(v) for v in vs]
        hbs = [bytes.fromhex(h) for h in hs]
        out.append(f"\n  [{gname}]")

        # 4->1 en texto
        for sep_name, sep in (("none", ""), ("space", " "), ("nl", "\n")):
            joined = sep.join(vs)
            hj = sha256_hex(joined)
            if sep_name == "none":
                out.append(f"    4->1 concat(''):      len={len(joined)} sha256={hj}")
            test_key(f"{gname} 4->1({sep_name}) raw", joined.encode("utf-8"))
            test_key(f"{gname} 4->1({sep_name}) sha", hj.encode("ascii"))

        # 1->1 y luego 4->1
        # a) concat 4 hashes hex (256 chars) y sha256
        h256 = "".join(hs)
        sh256 = sha256_hex(h256)
        out.append(f"    a) h1+h2+h3+h4 (256c): {h256[:48]}... -> sha256={sh256}")
        test_key(f"{gname} a) h256", h256.encode("ascii"))
        test_key(f"{gname} a) sha(h256)", sh256.encode("ascii"))

        # b) concat 4 digests binarios (128B) -> sha256
        b128 = b"".join(hbs)
        sb128 = sha256_hex(b128)
        out.append(f"    b) b1+b2+b3+b4 (128B): sha256={sb128}")
        test_key(f"{gname} b) b128", b128)
        test_key(f"{gname} b) sha(b128)", sb128.encode("ascii"))

        # c) XOR de los 4 digests
        xor32 = bytes(hbs[0][i] ^ hbs[1][i] ^ hbs[2][i] ^ hbs[3][i] for i in range(32))
        out.append(f"    c) XOR 4 digests:      {xor32.hex()}")
        test_key(f"{gname} c) xor_bin", xor32)
        test_key(f"{gname} c) xor_hex", xor32.hex().encode("ascii"))

        # d) Pipe encadenado: H(H(H(H(V1)+V2)+V3)+V4)
        cur = sha256_hex(v1)
        for vx in (v2, v3, v4):
            cur = sha256_hex(cur + vx)
        out.append(f"    d) pipe encadenado:    {cur}")
        test_key(f"{gname} d) pipe", cur.encode("ascii"))

        # e) Four first chars/bytes de variables y hashes
        ff_v4 = "".join(v[:4] for v in vs)
        ff_h4 = "".join(h[:4] for h in hs)
        ff_h8 = "".join(h[:8] for h in hs)
        out.append(f"    e) four first:         v[:4]={ff_v4!r} | h[:4]={ff_h4} | h[:8]={ff_h8}")
        for ff in (ff_v4, ff_h4, ff_h8):
            test_key(f"{gname} e) {ff} raw", ff.encode("utf-8"))
            test_key(f"{gname} e) {ff} sha", sha256_hex(ff).encode("ascii"))

    out.append(f"\n--- 3.3 TODOS LOS CASOS CON PADDING PKCS#7 VALIDO (de {total_evals:,} evals) ---")
    if not valid_paddings:
        out.append("  (Ninguno produjo padding PKCS#7 valido)")
    else:
        out.append(f"  Total casos con padding PKCS#7 valido: {len(valid_paddings)} (esperado por azar ~{total_evals/256:.1f})")
        for lbl, fn, md, pw_s, plen, racha, ratio, pt_up in valid_paddings:
            ascii_prev = "".join(chr(b) if 32 <= b <= 126 else "." for b in pt_up[:64])
            out.append(
                f"  - [{fn} | {md}] {lbl}\n"
                f"      len={plen}B | racha={racha} | ratio={ratio:.3f} | hex={pt_up[:32].hex()} | ascii={ascii_prev!r}"
            )
    return "\n".join(out) + "\n"


def block4_1for1_4for1_dbbi_faed() -> str:
    sopa = "".join((BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").split())
    dbbi = sopa[0:91]
    faed = sopa[195:765]

    def show_transforms(name: str, s: str) -> list[str]:
        d19 = "".join(str(ord(c) - ord("a") + 1) for c in s)
        # 1. Reemplazar 'd' (4) -> 'a' (1) o '4' -> '1'
        d_to_a = s.replace("d", "a")
        # 2. En digitos 1..9: '4' -> '1'
        dig_4to1 = d19.replace("4", "1")
        # 3. Escapes a(1) y d(4) en checkerboard (como 1 y 4 en Fase 3.2):
        #    recorrer s consumiendo 2 si es 'a' o 'd', sino 1
        tokens_ad = []
        i = 0
        while i < len(s):
            if s[i] in ("a", "d") and i + 1 < len(s):
                tokens_ad.append(s[i:i + 2])
                i += 2
            else:
                tokens_ad.append(s[i])
                i += 1
        return [
            f"--- {name} ({len(s)} chars) ---",
            f"  Original letras:   {s}",
            f"  Original 1..9:     {d19}",
            f"  d(4)->a(1) letras: {d_to_a}",
            f"  4->1 digitos:      {dig_4to1}",
            f"  Escapes a/d (1/4): {' '.join(tokens_ad)}  (total={len(tokens_ad)} tokens)",
        ]

    out = [
        "=" * 80,
        "BLOQUE 4: TRADUCCION DIRECTA '1 FOR 1, 4 FOR 1' EN dbbi (91) Y faed[:150]",
        "=" * 80,
    ]
    out.extend(show_transforms("dbbi", dbbi))
    out.append("")
    out.extend(show_transforms("faed[:150]", faed[:150]))
    return "\n".join(out) + "\n"


def main() -> None:
    t0 = time.time()
    targets = gsmg_oracle.cargar_4_candados(BASE_DIR)

    b1 = block1_walkthrough()
    b2 = block2_openssl_bin()
    b3 = block3_4por1(targets)
    b4 = block4_1for1_4for1_dbbi_faed()

    full = b1 + "\n" + b2 + "\n" + b3 + "\n" + b4 + f"\n[Completado en {time.time() - t0:.2f}s]\n"
    out_path = BASE_DIR / "INSPECCION_OPENSSL_Y_4POR1.md"
    out_path.write_text(full, encoding="utf-8")

    print(full)
    print(f"[OK] Guardado en {out_path} ({len(full):,} chars)")


if __name__ == "__main__":
    main()
