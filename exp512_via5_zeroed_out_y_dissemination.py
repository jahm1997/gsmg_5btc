"""
Exp 512 — Ejecución Profunda de Vía 5 (Complementaria A):
"Zeroed out" (#8000: "along the way, some characters need to be zeroed out") +
"Temporary dissemination of the code you hopefully carry" (Arquitecto).

Protocolo /strict-compliance (Sección 11):
- Control positivo obligatorio sobre Fase 2 ('causality').
- Familias ortogonales:
  A) Zero-out ('0') y borrado en posiciones primas / compuestas / vocales / 'o' / 'z,e,r,o' sobre
     los códigos cargados (F1, F2, F3, F3.2, SalPhaseIon URL + hashes + M91 + piezas SalPhaseIon).
  B) "Temporary dissemination": versión con espacios (connected not enf) + zero-out de caracteres
     de enlace / puntuación / prefijos (0x, spaces -> 0) en los códigos previos.
  C) Zero-out / eliminación de ceros '0' y primos {2,3,5,7} en los hashes hexadecimales cargados
     (F2, F3, F3.2, SalPhaseIon URL) y en `matrixsumlist`.
  D) Zero-out de los no-primos / 'b' en `dbbi` y `M91` como prefijo/combinación.
"""

import os
import sys
import hashlib
import base64

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    return all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))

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
    print("EXP 512: VÍA 5 — ZEROED OUT (#8000) + TEMPORARY DISSEMINATION")
    print("=" * 76)

    # Control positivo obligatorio
    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo control positivo!"
    print("[OK] Control positivo Fase 2 ('causality') verificado.")

    cts = load_ciphertexts()
    cands = set()

    # Códigos reales cargados "along the way"
    codes = {
        "F1": "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "F1_spaced": "the flower blossoms through what seems to be a concrete surface",
        "F2": "causality",
        "F3": "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "F32": "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "F32_spaced": "jacque fresco giveit just one second heisenbergs uncertainty principle",
        "F32_spaced_full": "jacque fresco give it just one second heisenberg's uncertainty principle",
        "Salph_url": "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "M91": "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "M91_low": "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "S_all": "matrixsumlistlastwordsbeforearchichoicethispasswordenter",
        "S_tokens": "matrixsumlist lastwordsbeforearchichoice thispassword enter",
        "lw": "lastwordsbeforearchichoice",
        "tp": "thispassword",
        "msl_digits": "13112202153382732",
        "msl_610": "6108766549978798108108736759668",
    }

    # FAMILIA A & B: Transformaciones zero-out y diseminación sobre cada código
    for name, s in codes.items():
        # 1. Zero-out en índices primos (0-based y 1-based)
        cands.add("".join("0" if is_prime(i) else ch for i, ch in enumerate(s)))
        cands.add("".join("0" if is_prime(i + 1) else ch for i, ch in enumerate(s)))
        # 2. Zero-out en vocales / 'o' / 'zero'
        cands.add("".join("0" if ch.lower() in "aeiou" else ch for ch in s))
        cands.add("".join("0" if ch.lower() == "o" else ch for ch in s))
        cands.add("".join("0" if ch.lower() in "zero" else ch for ch in s))
        # 3. Borrar '0' / 'o' / espacios / caracteres en índices primos
        cands.add(s.replace("0", ""))
        cands.add(s.replace("o", "").replace("O", ""))
        cands.add(s.replace(" ", "0"))
        cands.add("".join(ch for i, ch in enumerate(s) if not is_prime(i + 1)))
        # 4. Solo los caracteres en índices primos
        cands.add("".join(ch for i, ch in enumerate(s) if is_prime(i + 1)))
        cands.add("".join(ch for i, ch in enumerate(s) if is_prime(i)))

    # FAMILIA C: Hashes hexadecimales acumulados + zero-out de primos {2,3,5,7} o índices primos
    hashes = {
        "H_F1": sha256_hex(codes["F1"]),
        "H_F2": sha256_hex(codes["F2"]),
        "H_F3": sha256_hex(codes["F3"]),
        "H_F32": sha256_hex(codes["F32"]),
        "H_Salph": sha256_hex(codes["Salph_url"]),
    }
    for hname, hv in hashes.items():
        # Reemplazar dígitos primos {2,3,5,7} por '0' o quitar '0'
        cands.add("".join("0" if c in "2357" else c for c in hv))
        cands.add(hv.replace("0", ""))
        cands.add("".join("0" if is_prime(i + 1) else c for i, c in enumerate(hv)))
        cands.add("".join("0" if is_prime(i) else c for i, c in enumerate(hv)))

    # Concatenación de los hashes cargados (con y sin ceros)
    h_chain = "".join(hashes.values())
    cands.add(h_chain)
    cands.add(h_chain.replace("0", ""))
    cands.add("".join("0" if is_prime(i + 1) else c for i, c in enumerate(h_chain)))

    # Combinaciones de código cargado con SalPhaseIon
    for prefix in [codes["F1"], codes["F2"], codes["F32"], codes["Salph_url"]]:
        cands.add(f"{prefix}thispassword")
        cands.add(f"{prefix}lastwordsbeforearchichoice")
        cands.add(f"{prefix}matrixsumlist")
        cands.add(f"{prefix}0{codes['tp']}")

    print(f"Total candidatos únicos Vía 5: {len(cands)}")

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

    print(f"Total evaluaciones AES-256-CBC en Vía 5: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
