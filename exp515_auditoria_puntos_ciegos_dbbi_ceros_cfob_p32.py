"""
Exp 515 — Auditoría Quirúrgica de los Puntos Ciegos (Exps 508-514):
1) DBBI con 'b' como cero / delimitador -> decodificación Base-10 / Base-9 -> Hex -> ASCII / EBCDIC
   (NO meter dbbi crudo a AES, sino decodificarlo primero como etiqueta/instrucción igual que agda y cfob!):
   - Caso 1A: Las 15 'b' de los 3 muros [C04, C06, C10] puestas a '0' (resto a..i = 1..9)
   - Caso 1B: Las 10 'b' fuera de los muros puestas a '0' (exactamente 10 ceros = 10.9% de 91!)
   - Caso 1C: Todas las 25 'b' puestas a '0'
   - Caso 1D: 'bb' -> '0' (3 ceros) y 'b' simples eliminadas -> 66 dígitos + 3 ceros = 69 dígitos
   - Caso 1E: Los 26 segmentos de dbbi.split('b') en Base-10 / Base-9 -> mod 26 / bytes / ASCII
2) Vía 1 ("our first hint" = WARNING LOGIC CAN YOU DIG IT | "your last command" = HASHTHETEXT / openssl)
   + decodificación Hex de los 7 slices de cfob.
3) Ruta 1 de 2019 (ct_p32_trailing): sustitución directa de piezas VIC (fubcd=K, oracle=Q, thingky, mvps)
   en el tablero FEN / 2x14 / sad (0x5AD) sin anacronismos posteriores a 2019.
"""

import os
import sys
import hashlib
import base64

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)

from gsmg_oracle import evaluar_candidato_aes, racha_imprimible

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def int_to_bytes_safe(n: int) -> bytes:
    if n <= 0:
        return b""
    h = hex(n)[2:]
    if len(h) % 2 == 1:
        h = "0" + h
    return bytes.fromhex(h)

def inspect_bytes(label: str, b: bytes, cands: set):
    if not b:
        print(f"  {label:38s}: <VACÍO>")
        return
    r_asc = racha_imprimible(b)
    p_asc = sum(1 for x in b if 32 <= x <= 126)
    asc_preview = "".join(chr(x) if 32 <= x <= 126 else "." for x in b)
    eb_str = b.decode("cp273", errors="replace")
    r_eb = racha_imprimible(eb_str.encode("latin1", errors="ignore"))
    print(f"  {label:38s}: len={len(b):2d} | racha={r_asc:2d} ({p_asc}/{len(b)}) | hex={b.hex()[:28]}... | ascii={asc_preview}")
    if r_eb >= 6:
        print(f"     -> [EBCDIC cp1141 racha={r_eb}]: {eb_str!r}")
    cands.add(b.hex())
    if r_asc >= 6:
        cands.add(asc_preview)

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
    print("=" * 80)
    print("EXP 515: AUDITORÍA QUIRÚRGICA DE PUNTOS CIEGOS (DBBI->HEX, CFOB, P32 2019)")
    print("=" * 80)

    # Control positivo obligatorio
    sopa = open(os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt"), "r", encoding="utf-8").read().strip()
    parts = sopa.split("z")
    dbbi = parts[0][:91]
    agda = parts[1]
    cfob = parts[2]
    assert len(dbbi) == 91
    agda_out = int_to_bytes_safe(int("".join("0" if c == "o" else str(ord(c)-96) for c in agda), 10)).decode("ascii")
    cfob_out = int_to_bytes_safe(int("".join("0" if c == "o" else str(ord(c)-96) for c in cfob), 10)).decode("ascii")
    assert agda_out == "lastwordsbeforearchichoice" and cfob_out == "thispassword"
    print(f"[OK] Control Sopa Decimal->Hex->ASCII: agda={agda_out}, cfob={cfob_out}")

    with open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb") as f:
        ct_p2 = base64.b64decode(b"".join(f.read().split()))
    ctrl = evaluar_candidato_aes(ct_p2, sha256_hex("causality").encode())
    assert ctrl and ctrl["tipo"] == "ASCII_TEXT"
    print("[OK] Control Positivo Oráculo Fase 2 ('causality') verificado.")

    cts = load_ciphertexts()
    cands = set()

    # =========================================================================
    # BLOQUE 1: DBBI DECODIFICADO VÍA DECIMAL / BASE-9 -> HEX -> ASCII
    # =========================================================================
    print("\n[BLOQUE 1] DBBI con 'b' como cero / delimitador -> Hex -> ASCII:")
    wall_cols = {4, 6, 10}

    # Caso 1A: 15 'b' de los 3 muros [C04, C06, C10] -> '0'
    digs_1A = "".join(
        "0" if (dbbi[i] == "b" and (i % 13) in wall_cols) else str(ord(dbbi[i]) - 96)
        for i in range(91)
    )
    # Caso 1B: 10 'b' fuera de los muros -> '0'
    digs_1B = "".join(
        "0" if (dbbi[i] == "b" and (i % 13) not in wall_cols) else str(ord(dbbi[i]) - 96)
        for i in range(91)
    )
    # Caso 1C: Todas las 25 'b' -> '0'
    digs_1C = "".join("0" if c == "b" else str(ord(c) - 96) for c in dbbi)
    # Caso 1D: 'bb' -> '0' (3 ceros) y 'b' simples eliminadas -> 66 + 3 = 69 dígitos!
    s_1D = dbbi.replace("bb", "0").replace("b", "")
    digs_1D = "".join("0" if c == "0" else str(ord(c) - 96) for c in s_1D)
    print(f"  Caso 1D len={len(digs_1D)} (esperado 69 = 66 dígitos + 3 ceros): {digs_1D}")

    # También versión con a=0..i=8 (donde 'b' sigue siendo '0' en los muros/fuera, o se ajusta)
    for cname, dstr in [
        ("1A_15b_muros=0", digs_1A),
        ("1B_10b_fuera=0", digs_1B),
        ("1C_25b_todas=0", digs_1C),
        ("1D_bb=0_b_del_69d", digs_1D),
    ]:
        inspect_bytes(f"{cname} (Base10->Hex)", int_to_bytes_safe(int(dstr, 10)), cands)
        if set(dstr).issubset(set("012345678")):
            inspect_bytes(f"{cname} (Base9->Hex)", int_to_bytes_safe(int(dstr, 9)), cands)
        # Reversa
        inspect_bytes(f"{cname}_rev (Base10->Hex)", int_to_bytes_safe(int(dstr[::-1], 10)), cands)

    # Caso 1E: Los 26 segmentos de dbbi.split('b') sin sumar: int(seg, 10) y int(seg, 9) -> mod 26 / bytes
    segs = dbbi.split("b")
    vals_b10 = [int("".join(str(ord(c)-96) for c in sg)) if sg else 0 for sg in segs]
    vals_b9  = [int("".join(str(ord(c)-96) for c in sg), 9) if sg else 0 for sg in segs if set(sg).issubset("abcdefgh")]
    mod26_a0 = "".join(chr(v % 26 + 97) for v in vals_b10)
    mod26_a1 = "".join(chr((v - 1) % 26 + 97) for v in vals_b10 if v > 0)
    print(f"  1E_segs_b10_mod26 (26 letras, a=0): {mod26_a0}")
    print(f"  1E_segs_b10_mod26 (23 no-0, a=1)  : {mod26_a1}")
    cands.update([mod26_a0, mod26_a1])

    # =========================================================================
    # BLOQUE 2: VÍA 1 — "OUR FIRST HINT" (WARNING LOGIC CAN YOU DIG IT) + "YOUR LAST COMMAND" (HASHTHETEXT)
    # =========================================================================
    print("\n[BLOQUE 2] Vía 1 — WARNING LOGIC CAN YOU DIG IT / HASHTHETEXT / 7 slices de cfob:")
    fh_2019 = [
        "WARNING LOGIC CAN YOU DIG IT",
        "warninglogiccanyoudigit",
        "warning logic can you dig it",
        "WARNINGLOGIC",
        "warninglogic",
        "WARNING + LOGIC - CAN YOU DIG IT",
        "HASHTHETEXT",
        "hashthetext",
        "openssl enc -aes-256-cbc -d -a",
        "gsmg.io/theseedisplanted",
    ]
    for fh in fh_2019:
        cands.add(fh)
        cands.add(sha256_hex(fh))
        cands.add(f"thispassword{sha256_hex(fh)}")
        cands.add(f"thispassword\n{sha256_hex(fh)}")
        cands.add(f"matrixsumlistlastwordsbeforearchichoicethispassword{sha256_hex(fh)}")

    # 7 slices de cfob [360, 26487, 4024, 70, 997, 4034, 1006948] -> hex
    cfob_nums = [360, 26487, 4024, 70, 997, 4034, 1006948]
    cfob_hex_parts = [hex(n)[2:] for n in cfob_nums]
    cfob_bytes = b"".join(int_to_bytes_safe(n) for n in cfob_nums)
    print(f"  cfob 7 slices hex: {cfob_hex_parts}")
    inspect_bytes("cfob 7 slices concat bytes", cfob_bytes, cands)

    # =========================================================================
    # BLOQUE 3: RUTA 1 DE 2019 (ct_p32_trailing) — SUSTITUCIÓN DE PIEZAS VIC EN TABLERO 14 / FEN
    # =========================================================================
    print("\n[BLOQUE 3] Ruta 1 2019 (ct_p32_trailing) — fubcd-king, oracle-queen, thingky mvps, sad board:")
    fen_f3 = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    # Sustituir K->fubcd, Q->oracle (y minúsculas)
    fen_sub = fen_f3.replace("K", "fubcd").replace("k", "fubcd").replace("Q", "oracle").replace("q", "oracle")
    cands.add(fen_sub)
    # Tablero VIC 2x14 ("as wide as the first one seen" = 14):
    vic28 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
    row1_14 = vic28[:14]
    row2_14 = vic28[14:]
    cands.update([
        f"{row1_14}\n{row2_14}",
        f"{row1_14} {row2_14}",
        vic28.replace("FUBCD", "K").replace("ORA.LE", "Q"),
        vic28.replace("FUBCD", "k").replace("ORA.LE", "q"),
        "0x5AD", "5AD", "5ad", "1453",  # 0x5AD = 1453
        "FUBCDKORA.LEQTHINGKYMVPS.JQZXW",
        "fubcdkoracleqthingkymvps",
        "fubcd-king & oracle-queen, thingky mvps",
    ])

    # Evaluar en Oráculo AES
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

    print(f"\nTotal candidatos únicos Exp 515: {len(cands)} | Evaluaciones AES: {tested} | Hits: {len(hits)}")

if __name__ == "__main__":
    main()
