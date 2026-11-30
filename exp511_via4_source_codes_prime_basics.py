"""
Exp 511 — Ejecución Profunda de Vía 4 (Opción 4 de jahm1997):
Diff del Arquitecto: "return to the source codes, allowing a temporary dissemination of the code
you hopefully carry, reinserting the prime basics"

Protocolo /strict-compliance (Sección 11):
- Capa 1: Ingesta exacta de `theseedisplanted.html`, `sopa_salphaseion_cruda.txt`, `architect_full_monologue.txt`,
  contrasenas previas y control positivo en `gsmg_oracle.py`.
- Capa 2/3: 4 Familias Ortogonales:
  A) "Prime basics" ({2,3,5,7} -> {b,c,e,g} en a=1..i=9, o {c,d,f,h} en a=0..i=8) aplicados como filtro/máscara/
     zero-out en `dbbi` (91), `faed` (570) y `s0` (91).
  B) Extracción de posiciones primas (0-based y 1-based) y re-inserción de primos básicos `2,3,5,7` / `2357`
     sobre los códigos cargados ("the code you hopefully carry": Fase 1, Fase 2, Fase 3, Fase 3.2, SalPhaseIon).
  C) Source code de `theseedisplanted.html` (8 imágenes, colores black/blue/red, comentario oculto) y
     `main.cpp#l1616` (Genesis block scriptSig hex & ASCII) cruzados con primos y piezas de SalPhaseIon.
  D) "Twenty-three ciphers, sixteen encryptions, seven intertwined passwords" (23, 16, 7) y diseminación
     de los hashes que ya cargamos (F1, F2, F3, F3.2, SalPhaseIon URL hash).
"""

import os
import sys
import hashlib
import base64
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes, racha_imprimible

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def primes_up_to(n: int):
    res = []
    for x in range(2, n + 1):
        if all(x % d != 0 for d in range(2, int(x ** 0.5) + 1)):
            res.append(x)
    return res

def load_ciphertexts():
    cts = {}
    for name, fname in [
        ("salph_inner", "ct_salphaseion.txt"),
        ("p32_trailing", "ct_p32_trailing.txt"),
        ("cosmic", "ct_cosmic.txt"),
    ]:
        p = os.path.join(BASE_DIR, fname)
        if os.path.exists(p):
            with open(p, "rb") as f:
                raw = f.read().strip()
                cts[name] = raw if raw.startswith(b"Salted__") else base64.b64decode(b"".join(raw.split()))
    return cts

def main():
    print("=" * 76)
    print("EXP 511: VÍA 4 — SOURCE CODES + TEMPORARY DISSEMINATION + PRIME BASICS")
    print("=" * 76)

    # Control positivo obligatorio
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo control positivo!"
    print("[OK] Control positivo Fase 2 ('causality') verificado.")

    sopa = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    p0 = sopa.split("z")[0]
    dbbi = p0[:91]
    faed = p0[195:]
    s0 = "".join(chr(((ord(dbbi[i]) - ord(M91.lower()[i])) % 26) + 97) for i in range(91))

    cts = load_ciphertexts()
    cands = set()

    # =========================================================================
    # FAMILIA A: "PRIME BASICS" {2, 3, 5, 7} -> {b, c, e, g} EN DBBI (91), FAED (570) Y S0
    # =========================================================================
    print("\n[FAMILIA A] Prime basics {2,3,5,7} ({b,c,e,g} en a=1..9 y {c,d,f,h} en a=0..8):")
    pb_a1 = set("bceg")   # 2, 3, 5, 7 en a=1..9
    pb_a0 = set("cdfh")   # 2, 3, 5, 7 en a=0..8

    for name, seq in [("dbbi", dbbi), ("faed", faed)]:
        only_pb1 = "".join(c for c in seq if c in pb_a1)
        no_pb1   = "".join(c for c in seq if c not in pb_a1)
        only_pb0 = "".join(c for c in seq if c in pb_a0)
        no_pb0   = "".join(c for c in seq if c not in pb_a0)
        # Reemplazar no-primos por '0' o espacio, o primos por '0'
        z_non_pb1 = "".join(c if c in pb_a1 else "0" for c in seq)
        z_pb1     = "".join("0" if c in pb_a1 else c for c in seq)
        print(f"  {name}: len(only_bceg)={len(only_pb1)}, len(no_bceg)={len(no_pb1)}, len(only_cdfh)={len(only_pb0)}")
        cands.update([only_pb1, no_pb1, only_pb0, no_pb0, z_non_pb1, z_pb1])

    # Índices primos en dbbi (91), M91 (91) y s0 (91):
    pr_91 = set(primes_up_to(90))
    for base_idx in [0, 1]:
        d_pr = "".join(dbbi[i] for i in range(91) if (i + base_idx) in pr_91)
        m_pr = "".join(M91[i] for i in range(91) if (i + base_idx) in pr_91)
        s_pr = "".join(s0[i] for i in range(91) if (i + base_idx) in pr_91)
        d_npr = "".join(dbbi[i] for i in range(91) if (i + base_idx) not in pr_91)
        m_npr = "".join(M91[i] for i in range(91) if (i + base_idx) not in pr_91)
        s_npr = "".join(s0[i] for i in range(91) if (i + base_idx) not in pr_91)
        print(f"  Primos (base={base_idx}, n={len(d_pr)}): dbbi={d_pr} | M91={m_pr} | s0={s_pr}")
        cands.update([d_pr, m_pr, m_pr.lower(), s_pr, d_npr, m_npr, m_npr.lower(), s_npr])

    # =========================================================================
    # FAMILIA B: "THE CODE YOU HOPEFULLY CARRY" + REINSERTAR PRIMOS BÁSICOS (2,3,5,7)
    # =========================================================================
    print("\n[FAMILIA B] 'The code you hopefully carry' (F1, F2, F3, F3.2, SalPhaseIon) + prime basics:")
    carried_codes = {
        "F1_pw": "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "F2_pw": "causality",
        "F3_pw": "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "F32_pw": "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "Salph_url_in": "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "Salph_url_hash": "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "F32_hash": "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c",
        "Genesis_ascii": "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
        "Genesis_hex": "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
    }

    for cname, cval in carried_codes.items():
        pr_set = set(primes_up_to(len(cval)))
        ext_0 = "".join(cval[i] for i in range(len(cval)) if i in pr_set)
        ext_1 = "".join(cval[i] for i in range(len(cval)) if (i + 1) in pr_set)
        no_0  = "".join(cval[i] for i in range(len(cval)) if i not in pr_set)
        no_1  = "".join(cval[i] for i in range(len(cval)) if (i + 1) not in pr_set)
        # Reinsertar "2357" o "2,3,5,7" al inicio/final o en los espacios
        cands.update([
            ext_0, ext_1, no_0, no_1,
            f"2357{cval}", f"{cval}2357",
            f"2,3,5,7{cval}", f"{cval}2,3,5,7",
            cval.replace(" ", "2357"),
        ])
        # Extraer los 4 primos básicos {2, 3, 5, 7} de la cadena (0-based y 1-based)
        if len(cval) > 8:
            cands.add("".join(cval[p] for p in (2, 3, 5, 7)))
            cands.add("".join(cval[p - 1] for p in (2, 3, 5, 7)))

    # =========================================================================
    # FAMILIA C: SOURCE CODE DE THESEEDISPLANTED.HTML (8 IMÁGENES Y COMENTARIO)
    # =========================================================================
    print("\n[FAMILIA C] Source code de theseedisplanted.html:")
    html_raw = open(os.path.join(BASE_DIR, "theseedisplanted.html"), "r", encoding="utf-8").read()
    # Tokens de los nombres de archivo de imágenes:
    img_tokens_all = [
        "banking", "war", "ca", "dig", "i", "lock", "lo",
        "crypto", "gic", "n", "you", "open", "lock", "n", "ing", "t"
    ]
    # Solo los tokens ocultos (quitando war, ning, lo, gic que forman warning+logic):
    hidden_img_words = ["banking", "ca", "dig", "i", "lock", "crypto", "n", "you", "open", "lock", "n", "ing", "t"]
    # Colores de las 8 imágenes en orden:
    # black, blue, blue, blue, red, red, red, red -> B=1, U=3, R=4 -> 134, 1,3,4
    # O las palabras por color:
    black_w = "bankingwar"
    blue_w = "cadiglocklo"
    red_w = "cryptogicnyouopenlockningt"
    cands.update([
        black_w, blue_w, red_w,
        f"{black_w}{blue_w}{red_w}",
        f"{blue_w}{red_w}{black_w}",
        "Nice to see you around! Good luck little bunny hunter ;)",
        "NicetoseeyouaroundGoodlucklittlebunnyhunter",
        "goodlucklittlebunnyhunter",
        "littlebunnyhunter",
        "phase1verification",
        "/phase1verification",
    ])
    # Extraer caracteres primos del HTML completo (0-based y 1-based):
    pr_html = set(primes_up_to(len(html_raw)))
    cands.add("".join(html_raw[i] for i in range(len(html_raw)) if (i + 1) in pr_html))

    # =========================================================================
    # FAMILIA D: "23 CIPHERS, 16 ENCRYPTIONS, 7 INTERTWINED PASSWORDS" + REINSERTAR PRIMOS EN F3.2 / SALPH
    # =========================================================================
    print("\n[FAMILIA D] Números del Arquitecto (2,3,5,7 | 23,16,7 | 140) sobre hashes/cadenas:")
    # ¿Qué pasa si en los hashes de 64 chars (F3.2 y Salph URL) extraemos los índices primos (hay 18 primos < 64)
    # o los índices {2,3,5,7} / {23,16,7}?
    for hname in ("Salph_url_hash", "F32_hash"):
        hv = carried_codes[hname]
        pr64 = primes_up_to(63)
        h_pr1 = "".join(hv[p - 1] for p in pr64)
        h_pr0 = "".join(hv[p] for p in pr64)
        h_nop1 = "".join(hv[i] for i in range(64) if (i + 1) not in pr64)
        cands.update([h_pr1, h_pr0, h_nop1])

    # Combinaciones con las piezas decodificadas de SalPhaseIon:
    # matrixsumlist, lastwordsbeforearchichoice, thispassword, enter
    for pb_tok in ["2357", "2,3,5,7", "2 3 5 7", "bceg", "primebasics", "sourcecodes", "23167", "23,16,7"]:
        cands.add(f"matrixsumlist{pb_tok}lastwordsbeforearchichoice{pb_tok}thispassword")
        cands.add(f"thispassword{pb_tok}lastwordsbeforearchichoice")
        cands.add(f"lastwordsbeforearchichoice{pb_tok}")
        cands.add(f"{pb_tok}lastwordsbeforearchichoice")

    # =========================================================================
    # EVALUACIÓN EN ORÁCULO AES
    # =========================================================================
    hits = []
    tested = 0
    for cand in sorted(cands):
        if not cand:
            continue
        for pw_bytes in [sha256_hex(cand).encode("ascii"), cand.encode("utf-8")]:
            for ct_name, ct_raw in cts.items():
                tested += 1
                res = evaluar_candidato_aes(ct_raw, pw_bytes)
                if res:
                    hits.append((ct_name, cand, res))
                    print(f"[HIT!] {ct_name}: {cand!r} -> {res}")

    print(f"\nTotal candidatos únicos Vía 4: {len(cands)} | Evaluaciones AES: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
