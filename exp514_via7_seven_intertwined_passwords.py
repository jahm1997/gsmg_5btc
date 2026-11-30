"""
Exp 514 — Ejecución Profunda de Vía 7 (Complementaria C):
Las "Seven Intertwined Passwords" con una herramienta/representación distinta por pieza.

Protocolo /strict-compliance (Sección 11):
- Control positivo obligatorio sobre Fase 2 ('causality').
- Familias ortogonales:
  A) Las 7 contraseñas/respuestas oficiales del recorrido completo del puzzle (F0..F3.2.2 + Decentraland),
     combinadas en cadena, por hashes SHA-256 concatenados, o mediante XOR de los 7 digests de 32 bytes.
  B) Las 7 piezas de SalPhaseIon procesadas cada una por su herramienta nativa (Binario, Base10->Hex,
     EBCDIC cp1141, Beaufort THEMATRIXHASYOU, VIC FUBCDORA..., SHA-256) y ensambladas en `ans` + `shabefanstoo`.
  C) Cifrado/Descifrado cruzado (Beaufort / Vigenère) entre las piezas de SalPhaseIon (`dbbi`, `faed`, `s0`)
     y las llaves de herramientas previas (`THEMATRIXHASYOU`, `THISPASSWORD`, `MATRIXSUMLIST`, `CAUSALITY`).
"""

import os
import sys
import hashlib
import base64
from itertools import permutations

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def sha256_raw(s: str) -> bytes:
    return hashlib.sha256(s.encode("utf-8")).digest()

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

def beaufort(text: str, key: str) -> str:
    t = text.lower()
    k = key.lower()
    return "".join(chr(((ord(k[i % len(k)]) - ord(ch)) % 26) + 97) for i, ch in enumerate(t))

def vigenere_dec(text: str, key: str) -> str:
    t = text.lower()
    k = key.lower()
    return "".join(chr(((ord(ch) - ord(k[i % len(k)])) % 26) + 97) for i, ch in enumerate(t))

def main():
    print("=" * 76)
    print("EXP 514: VÍA 7 — SEVEN INTERTWINED PASSWORDS (HERRAMIENTA POR PIEZA)")
    print("=" * 76)

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT", "Fallo control positivo!"
    print("[OK] Control positivo Fase 2 ('causality') verificado.")

    sopa = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    p0 = sopa.split("z")[0]
    dbbi = p0[:91]
    faed = p0[195:]

    cts = load_ciphertexts()
    cands = set()

    # FAMILIA A: Las 7 contraseñas reales del camino (F0 -> F3.2.2 -> SalPhaseIon)
    seven_official = [
        "theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "causalitySafenetLunaHSM111100x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    ]
    seven_alt = [
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "causality",
        "SafenetLunaHSM",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "THEMATRIXHASYOU",
        "FUBCDORA.LETHINGKYMVPS.JQZXW",
        "HASHTHETEXT",
    ]

    for lst in (seven_official, seven_alt):
        for sep in ["", " ", "\n"]:
            cands.add(sep.join(lst))
            cands.add(sep.join(lst[::-1]))
            cands.add(sep.join(sha256_hex(x) for x in lst))
        # XOR de los 7 hashes SHA-256 (32 bytes -> hex)
        xor_acc = bytes(32)
        for x in lst:
            h = sha256_raw(x)
            xor_acc = bytes(a ^ b for a, b in zip(xor_acc, h))
        cands.add(xor_acc.hex())

    # FAMILIA B: Las 7 piezas de SalPhaseIon + herramientas nativas
    # [matrixsumlist, lastwordsbeforearchichoice, thispassword, enter, ourfirsthintisyourlastcommand, THEMATRIXHASYOU, FUBCDORA...]
    salph_7 = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "enter",
        "ourfirsthintisyourlastcommand",
        "THEMATRIXHASYOU",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    ]
    for sep in ["", " ", "\n"]:
        cands.add(sep.join(salph_7))
        cands.add(sep.join(sha256_hex(x) for x in salph_7))
    xor_s7 = bytes(32)
    for x in salph_7:
        h = sha256_raw(x)
        xor_s7 = bytes(a ^ b for a, b in zip(xor_s7, h))
    cands.add(xor_s7.hex())

    # FAMILIA C: Beaufort / Vigenère sobre dbbi y faed con las llaves de las herramientas previas
    keys = [
        "THEMATRIXHASYOU",
        "THISPASSWORD",
        "MATRIXSUMLIST",
        "LASTWORDSBEFOREARCHICHOICE",
        "CAUSALITY",
        "OURFIRSTHINTISYOURLASTCOMMAND",
        "FUBCDORALETHINGKYMVPSJQZXW",
    ]
    for k in keys:
        cands.add(beaufort(dbbi, k))
        cands.add(vigenere_dec(dbbi, k))
        cands.add(beaufort(faed, k))
        cands.add(vigenere_dec(faed, k))

    # Permutaciones de los 4 hashes de las piezas limpias de SalPhaseIon:
    # (matrixsumlist/13112202153382732, lastwordsbeforearchichoice, thispassword, ourfirsthintisyourlastcommand)
    core4 = [
        "matrixsumlist",
        "lastwordsbeforearchichoice",
        "thispassword",
        "ourfirsthintisyourlastcommand",
    ]
    for perm in permutations(core4):
        cands.add("".join(perm))
        cands.add("".join(sha256_hex(x) for x in perm))
        cands.add("\n".join(perm))

    print(f"Total candidatos únicos Vía 7: {len(cands)}")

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

    print(f"Total evaluaciones AES-256-CBC en Vía 7: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
