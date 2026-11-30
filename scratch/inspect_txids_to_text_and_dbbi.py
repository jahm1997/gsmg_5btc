#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inspect_txids_to_text_and_dbbi.py
Auditoria directa de los hashes / IDs de las transferencias (TX1, TX2, prevouts, raw tx, be5c8947...):
1. Medir longitudes exactas en hex, decimal, sin '0's, con primos->'0', y mapeo {0..9} <-> {o,a..i}.
2. Intentar pasar cada TXID/hash/campo a texto legible (ASCII, EBCDIC cp1141/cp037/cp500, Base64,
   Base58, a1z26, pares decimales, nibble ASCII, con primos a '0' y sin ceros).
3. Comparar directamente contra dbbi (91) y faed (570) y evaluar cualquier candidato emergente en gsmg_oracle.py.
"""

import base64
import hashlib
import json
import os
import sys

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
sys.path.insert(0, BASE_DIR)
import gsmg_oracle

with open(os.path.join(BASE_DIR, "bloques_salphaseion.json"), "r", encoding="utf-8") as f:
    BLOQUES = json.load(f)
DBBI = BLOQUES["dbbi"]
FAED = BLOQUES["faed"]
DBBI_DIGS = "".join(str(ord(c) - 96) for c in DBBI)
FAED_DIGS = "".join(str(ord(c) - 96) for c in FAED)


def is_prime(n: int) -> bool:
    return n >= 2 and all(n % d != 0 for d in range(2, int(n ** 0.5) + 1))


def read_varint(b: bytes, i: int):
    f = b[i]; i += 1
    if f < 0xFD:
        return f, i
    if f == 0xFD:
        return int.from_bytes(b[i:i + 2], "little"), i + 2
    if f == 0xFE:
        return int.from_bytes(b[i:i + 4], "little"), i + 4
    return int.from_bytes(b[i:i + 8], "little"), i + 8


def extract_all_tx_objects():
    objs = {}
    for fname, tag in (("gsmg_tx1.hex", "TX1"), ("gsmg_tx2.hex", "TX2")):
        raw_hex = open(os.path.join(BASE_DIR, fname), "r", encoding="utf-8").read().strip()
        raw = bytes.fromhex(raw_hex)
        txid_le = hashlib.sha256(hashlib.sha256(raw).digest()).digest()
        txid_be = txid_le[::-1].hex()
        objs[f"{tag}_txid_BE"] = txid_be
        objs[f"{tag}_txid_LE"] = txid_le.hex()
        objs[f"{tag}_raw_hex"] = raw_hex

        i = 4
        nin, i = read_varint(raw, i)
        for idx in range(nin):
            prev_le = raw[i:i + 32]; i += 32
            prev_be = prev_le[::-1].hex()
            objs[f"{tag}_in{idx}_prev_BE"] = prev_be
            objs[f"{tag}_in{idx}_prev_LE"] = prev_le.hex()
            i += 4
            slen, i = read_varint(raw, i)
            scr = raw[i:i + slen]; i += slen + 4
            if idx == 0 and tag == "TX1":
                siglen = scr[0]
                pklen = scr[1 + siglen]
                pub = scr[2 + siglen:2 + siglen + pklen]
                objs["PUB_uncomp"] = pub.hex()
                objs["PUB_PX"] = pub[1:33].hex()
                objs["PUB_PY"] = pub[33:65].hex()
    # TXID adicional visto en inspect_tx.py
    objs["EXTRA_be5c8947"] = "be5c8947a6f245c029a155c1d6fe2ea16d683482f87cadddc5e25c69ab14be9e"
    # Hash160s
    objs["H160_HALF"] = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
    objs["H160_LUCY"] = "4bc468447fe1b048ad030a2f9a125478eabc4ed6"
    # Concatenacion de TX1 inputs y TX1+TX2 txids
    objs["TX1_all3_prev_BE"] = objs["TX1_in0_prev_BE"] + objs["TX1_in1_prev_BE"] + objs["TX1_in2_prev_BE"]
    objs["TX1_plus_TX2_BE"] = objs["TX1_txid_BE"] + objs["TX2_txid_BE"]
    return objs


def check_text_decodings(label: str, raw_bytes: bytes, cands: set):
    out_notable = []
    # ASCII directo y reverso
    for dtag, rb in (("fwd", raw_bytes), ("rev", raw_bytes[::-1])):
        r = gsmg_oracle.racha_imprimible(rb)
        if r >= 4:
            vis = "".join(chr(x) if 32 <= x <= 126 else "." for x in rb[:80])
            out_notable.append((f"{label}|ASCII|{dtag}", r, vis))
        for cp in ("cp1141", "cp037", "cp500"):
            try:
                dec = rb.decode(cp, errors="ignore").encode("latin1", errors="ignore")
                rc = gsmg_oracle.racha_imprimible(dec)
                if rc >= 5:
                    out_notable.append((f"{label}|{cp}|{dtag}", rc, dec.decode("latin1")[:80]))
            except Exception:
                pass
        cands.add(rb.hex())
        try:
            cands.add(rb.decode("latin1"))
        except Exception:
            pass
    return out_notable


def main():
    # Controles positivos obligatorios
    ct2 = base64.b64decode(b"".join(open(os.path.join(BASE_DIR, "ct_phase2.txt"), "rb").read().split()))
    r2 = gsmg_oracle.evaluar_candidato_aes(ct2, hashlib.sha256(b"causality").hexdigest().encode())
    assert r2 and r2["accepted"]
    print(f"[PASS] Control positivo ct_phase2.txt OK (racha={r2['racha']})")

    objs = extract_all_tx_objects()
    print("\n" + "=" * 78)
    print("1. ANATOMIA LONGITUDINAL Y CONVERSIONES DE CADA HASH / ID DE TRANSFERENCIA")
    print("=" * 78)

    len91_matches = []
    notable_texts = []
    cands = set()

    # Mapear digitos 0..9 <-> o, a..i (para ver que sale con primos->0 o sin ceros)
    d2l = str.maketrans("0123456789", "oabcdefghi")

    for name, hx in objs.items():
        if name.endswith("_raw_hex"):
            b_raw = bytes.fromhex(hx)
            dec_str = str(int.from_bytes(b_raw, "big"))
            hx_no0 = hx.replace("0", "")
            dec_no0 = dec_str.replace("0", "")
            hx_zp_hex = "".join("0" if c in "2357bd" else c for c in hx)
            hx_zp_dec = "".join("0" if c in "2357" else c for c in hx)
            dec_zp = "".join("0" if c in "2357" else c for c in dec_str)
            print(
                f"  {name:18s}: hex={len(hx):3d} | hex_sin0={len(hx_no0):3d} | dec={len(dec_str):3d} | "
                f"dec_sin0={len(dec_no0):3d} | dec_sinPrimos={len(''.join(c for c in dec_str if c not in '2357')):3d}"
            )
            continue

        b_raw = bytes.fromhex(hx)
        n_int = int.from_bytes(b_raw, "big")
        dec_str = str(n_int)

        hx_no0 = hx.replace("0", "")
        dec_no0 = dec_str.replace("0", "")
        hx_zp_dec = "".join("0" if c in "2357" else c for c in hx)
        hx_zp_hex = "".join("0" if c in "2357bd" else c for c in hx)
        hx_del_p_dec = "".join(c for c in hx if c not in "2357")
        hx_del_p_hex = "".join(c for c in hx if c not in "2357bd")

        dec_zp = "".join("0" if c in "2357" else c for c in dec_str)
        dec_del_p = "".join(c for c in dec_str if c not in "2357")
        dec_zp_pos1 = "".join("0" if is_prime(i) else c for i, c in enumerate(dec_str, 1))
        dec_del_pos1 = "".join(c for i, c in enumerate(dec_str, 1) if not is_prime(i))

        hx_zp_pos1 = "".join("0" if is_prime(i) else c for i, c in enumerate(hx, 1))
        hx_del_pos1 = "".join(c for i, c in enumerate(hx, 1) if not is_prime(i))

        print(
            f"  {name:18s}: hex={len(hx):3d} sin0={len(hx_no0):3d} sinPdec={len(hx_del_p_dec):3d} sinPhex={len(hx_del_p_hex):3d} | "
            f"dec={len(dec_str):3d} dec_sin0={len(dec_no0):3d} dec_sinP={len(dec_del_p):3d}"
        )

        # Verificar si alguna variante mide 91, 63, 29 o aparece en/cerca de dbbi/faed
        variants = {
            "hx": hx,
            "hx_no0": hx_no0,
            "hx_zp_dec": hx_zp_dec,
            "hx_zp_hex": hx_zp_hex,
            "hx_del_p_dec": hx_del_p_dec,
            "hx_del_p_hex": hx_del_p_hex,
            "hx_zp_pos1": hx_zp_pos1,
            "hx_del_pos1": hx_del_pos1,
            "dec": dec_str,
            "dec_no0": dec_no0,
            "dec_zp": dec_zp,
            "dec_del_p": dec_del_p,
            "dec_zp_pos1": dec_zp_pos1,
            "dec_del_pos1": dec_del_pos1,
            "dec_letters": dec_str.translate(d2l),
            "dec_no0_letters": dec_no0.translate(d2l),
            "dec_zp_letters": dec_zp.translate(d2l),
        }

        for vname, sval in variants.items():
            cands.add(sval)
            cands.add(sval[::-1])
            if len(sval) in (91, 63, 29, 13, 14):
                len91_matches.append((name, vname, len(sval), sval))

            # Intentar decodificar bytes crudos o hex o pares decimales -> texto
            if vname.startswith("hx") and len(sval) % 2 == 0 and all(ch in "0123456789abcdef" for ch in sval):
                try:
                    notable_texts.extend(check_text_decodings(f"{name}:{vname}", bytes.fromhex(sval), cands))
                except Exception:
                    pass
            if vname.startswith("dec") and vname != "dec_letters" and not vname.endswith("_letters") and sval:
                # 1) entero decimal -> hex -> bytes (metodo inverso de agda/cfob!)
                try:
                    iv = int(sval, 10)
                    bh = iv.to_bytes(max(1, (iv.bit_length() + 7) // 8), "big")
                    notable_texts.extend(check_text_decodings(f"{name}:{vname}->bytes", bh, cands))
                except Exception:
                    pass
                # 2) pares de 2 digitos ASCII / a1z26
                pairs_a = []
                pairs_z = []
                for j in range(0, len(sval) - 1, 2):
                    pv = int(sval[j:j + 2])
                    if 32 <= pv <= 126:
                        pairs_a.append(chr(pv))
                    elif 1 <= pv <= 26:
                        pairs_z.append(chr(64 + pv))
                if len(pairs_a) >= 6:
                    notable_texts.append((f"{name}:{vname}|2digASCII", len(pairs_a), "".join(pairs_a)))
                if len(pairs_z) >= 8:
                    notable_texts.append((f"{name}:{vname}|2digA1Z26", len(pairs_z), "".join(pairs_z)))

    # Tambien probar ASCII/EBCDIC directo del txid en binario y como hex-a-texto
    print("\n" + "=" * 78)
    print("2. VARIANTES DE LONGITUD EXACTA 91 / 63 / 29 / 14 / 13")
    print("=" * 78)
    print(f"  Coincidencias de longitud: {len(len91_matches)}")
    for item in len91_matches[:20]:
        print("   ", item)

    print("\n" + "=" * 78)
    print("3. RACHAS DE TEXTO LEGIBLE EN CONVERSIONES DE TXIDs / HASHES (top 20)")
    print("=" * 78)
    notable_texts.sort(key=lambda x: -x[1])
    for item in notable_texts[:20]:
        print("   ", item)

    # 4. Comparacion directa de TX1 / TX2 / prevouts con DBBI (91) y FAED (570)
    print("\n" + "=" * 78)
    print("4. CRUCE DIRECTO DE TXIDs CON DBBI (91) Y FAED (570)")
    print("=" * 78)
    tx_targets = ["TX1_txid_BE", "TX1_txid_LE", "TX2_txid_BE", "TX2_txid_LE", "TX1_in0_prev_BE", "TX1_in1_prev_BE", "TX1_in2_prev_BE", "PUB_PX", "PUB_PY"]
    for tname in tx_targets:
        hx = objs[tname]
        dec_s = str(int(hx, 16))
        dec_no0 = dec_s.replace("0", "")
        # Mapeo a..i de digitos 1..9 sin ceros
        let_no0 = dec_no0.translate(str.maketrans("123456789", "abcdefghi"))
        # Substring en DBBI o FAED?
        in_d = any(let_no0[i:i + 5] in DBBI for i in range(max(0, len(let_no0) - 4)))
        in_f = any(let_no0[i:i + 6] in FAED for i in range(max(0, len(let_no0) - 5)))
        # Coincidencia posicional con DBBI_DIGS (primeros len(dec_no0))
        match_d = sum(1 for a, b in zip(dec_no0, DBBI_DIGS) if a == b)
        match_d_rev = sum(1 for a, b in zip(dec_no0[::-1], DBBI_DIGS) if a == b)
        print(f"  {tname:16s}: len_dec_no0={len(dec_no0):2d} | match_DBBI={match_d:2d} rev={match_d_rev:2d} | sub5_DBBI={in_d} sub6_FAED={in_f}")

        # Operar mod 9 / mod 10 entre TX dec_no0 (o hx_no0) y DBBI / FAED
        for base_s in (dec_s, dec_no0, hx, hx.replace("0", "")):
            if not base_s:
                continue
            # Solo digitos 0..9
            d_only = "".join(c for c in base_s if c.isdigit())
            if d_only:
                sub9 = "".join(chr(97 + (ord(DBBI[i]) - 97 - int(d_only[i % len(d_only)])) % 9) for i in range(91))
                add9 = "".join(chr(97 + (ord(DBBI[i]) - 97 + int(d_only[i % len(d_only)])) % 9) for i in range(91))
                cands.update([sub9, add9, sub9[::-1], add9[::-1]])
            # Hex (0..15) mod 26 / mod 9
            h_vals = [int(c, 16) for c in hx]
            sub26 = "".join(chr(97 + (ord(DBBI[i]) - 97 - h_vals[i % 64]) % 26) for i in range(91))
            add26 = "".join(chr(97 + (ord(DBBI[i]) - 97 + h_vals[i % 64]) % 26) for i in range(91))
            cands.update([sub26, add26])
            for cand_s in (sub26, add26):
                r = gsmg_oracle.racha_imprimible(cand_s.encode())
                # Chequear si aparecen palabras inglesas de 5+ letras
                if any(w in cand_s for w in ("the", "and", "yin", "yang", "prime", "half", "fund", "live", "key")):
                    cands.add(cand_s)

    # 5. Evaluar todos los candidatos en gsmg_oracle.py (3 candados x 2 MDs)
    targets = {
        fn: base64.b64decode(b"".join(open(os.path.join(BASE_DIR, fn), "rb").read().split()))
        for fn in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")
    }
    pws = set()
    for s in cands:
        if not s:
            continue
        for v in (s, s.lower(), s.upper()):
            b = v.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    print(f"\n[ORACULO] Evaluando {len(pws):,} passphrases contra 3 candados x 2 MDs...")
    hits = 0
    aes_ops = 0
    for pw in pws:
        for tname, ct_raw in targets.items():
            for md in ("sha256", "md5"):
                aes_ops += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res and res.get("accepted") and (res["tipo"] != "BAJA_ENTROPIA_ESTRUCTURADA" or res.get("entropia", 8.0) < 4.5):
                    hits += 1
                    print("[HIT!]", tname, md, pw[:64], res)
    print(f"[FIN] Evaluaciones AES={aes_ops:,} | Hits={hits}")


if __name__ == "__main__":
    main()
