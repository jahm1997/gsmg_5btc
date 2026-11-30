"""
Exp 541: Auditoria multi-idea sobre dbbi (91) y faed (570) bajo dec->hex->ascii y sumas matriciales:
  1) Controles positivos obligatorios:
     - agda (63) -> lastwordsbeforearchichoice
     - cfob (29) -> thispassword
     - Control sintetico: frase ASCII -> hex -> decimal -> sustituir '0' por una letra / Atbash -> recuperar 100%.
  2) Idea A (Zero-out de letras/clases + transformaciones elementales antes de dec->hex->ascii):
     - Reemplazar por '0': cada letra individual {a..i}, cada par (x,y), 'a'(1), primos {b,c,e,g}, compuestos {d,f,h,i}.
     - Transformaciones de secuencia: directo, reverso [::-1], Atbash en a..i (10-d), shift +k mod 9 (1..9),
       lectura por columnas 7x13 / 13x7 en dbbi y 19x30 / 30x19 / 15x38 / 10x57 en faed.
     - Medir ASCII imprimible en hex(int(s))[2:] (umbral >= 80% imprimible, y >= 70% [a-z]).
  3) Idea B (Zero-out como BORRADO de caracteres + dec->hex->ascii / Base9->Base10->Hex).
  4) Idea C (MatrixSumList de dbbi 7x13 / 13x7 y faed 19x30): sumas de filas y columnas -> hex/ascii/AES.
"""

import base64
import hashlib
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def dec_to_ascii_score(dec_str: str) -> tuple:
    if not dec_str or set(dec_str) == {"0"}:
        return 0.0, 0.0, ""
    try:
        hx = hex(int(dec_str))[2:]
    except ValueError:
        return 0.0, 0.0, ""
    if len(hx) % 2 == 1:
        hx = "0" + hx
    raw = bytes.fromhex(hx)
    pr = sum(1 for b in raw if 32 <= b <= 126) / len(raw)
    al = sum(1 for b in raw if 97 <= b <= 122) / len(raw)
    txt = "".join(chr(b) if 32 <= b <= 126 else "." for b in raw)
    return pr, al, txt


def cols_read(s: str, R: int, C: int) -> str:
    return "".join(s[r * C + c] for c in range(C) for r in range(R))


def main():
    t0 = time.time()
    print("Hola jahm1997!")

    raw = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
    p0, agda, cfob, p3, p4 = raw.split("z")
    dbbi, abba1, faed = p0[:91], p0[91:195], p0[195:]

    # 1) Controles positivos obligatorios
    tr_std = str.maketrans("abcdefghio", "1234567890")
    _, _, txt_agda = dec_to_ascii_score(agda.translate(tr_std))
    _, _, txt_cfob = dec_to_ascii_score(cfob.translate(tr_std))
    assert txt_agda == "lastwordsbeforearchichoice" and txt_cfob == "thispassword"
    print(f"[OK] Controles positivos dec->hex->ascii: agda='{txt_agda}', cfob='{txt_cfob}'")

    # Control sintetico con '0' oculto y Atbash
    syn_pt = b"thesecretpasswordisinside"
    syn_dec = str(int(syn_pt.hex(), 16))
    pr_syn, al_syn, txt_syn = dec_to_ascii_score(syn_dec)
    assert pr_syn == 1.0 and txt_syn == syn_pt.decode()
    print(f"[OK] Control positivo sintetico: len={len(syn_dec)} -> '{txt_syn}'")

    # Construir transformaciones de secuencia para dbbi y faed
    def gen_seq_variants(name: str, s: str, dims: list) -> list:
        out = [("direct", s), ("rev", s[::-1])]
        for R, C in dims:
            cr = cols_read(s, R, C)
            out.append((f"cols_{R}x{C}", cr))
            out.append((f"cols_{R}x{C}_rev", cr[::-1]))
        return out

    # Tablas de digitos: normal, Atbash (1..9 -> 9..1), shifts +1..+8 mod 9
    digit_maps = [("std", {c: str(i + 1) for i, c in enumerate("abcdefghi")})]
    digit_maps.append(("atbash", {c: str(9 - i) for i, c in enumerate("abcdefghi")}))
    for sh in range(1, 9):
        digit_maps.append((f"sh{sh}", {c: str(((i + sh) % 9) + 1) for i, c in enumerate("abcdefghi")}))

    # Conjuntos a poner en '0'
    zero_sets = [("none", set())]
    for ch in "abcdefghi":
        zero_sets.append((f"z_{ch}", {ch}))
    for i, c1 in enumerate("abcdefghi"):
        for c2 in "abcdefghi"[i + 1 :]:
            zero_sets.append((f"z_{c1}{c2}", {c1, c2}))
    zero_sets.append(("z_primes", set("bceg")))
    zero_sets.append(("z_comp", set("dfhi")))
    zero_sets.append(("z_a_comp", set("adfhi")))

    best_hits = []
    total_dec_evals = 0

    for name, s, dims in [
        ("dbbi", dbbi, [(7, 13), (13, 7)]),
        ("faed", faed, [(19, 30), (30, 19), (15, 38), (10, 57)]),
    ]:
        seqs = gen_seq_variants(name, s, dims)
        for s_lbl, seq in seqs:
            for d_lbl, dmap in digit_maps:
                for z_lbl, zset in zero_sets:
                    # Modo 1: reemplazar zset por '0'
                    mapped = "".join("0" if ch in zset else dmap[ch] for ch in seq)
                    total_dec_evals += 1
                    pr, al, txt = dec_to_ascii_score(mapped)
                    if pr >= 0.70 or al >= 0.50:
                        best_hits.append((pr + al, pr, al, name, f"{s_lbl}+{d_lbl}+{z_lbl}", txt[:60]))

                    # Modo 2: borrar zset (solo si zset no es vacio)
                    if zset and d_lbl in ("std", "atbash") and s_lbl in ("direct", "rev"):
                        stripped = "".join(dmap[ch] for ch in seq if ch not in zset)
                        total_dec_evals += 1
                        pr2, al2, txt2 = dec_to_ascii_score(stripped)
                        if pr2 >= 0.70 or al2 >= 0.50:
                            best_hits.append((pr2 + al2, pr2, al2, name, f"STRIP_{s_lbl}+{d_lbl}+{z_lbl}", txt2[:60]))

    best_hits.sort(reverse=True)
    print(f"\nEvaluaciones dec->hex->ascii: {total_dec_evals} | Sobre umbral: {len(best_hits)}")
    for _, pr, al, name, lbl, txt in best_hits[:12]:
        print(f"  pr={pr:.2f} al={al:.2f} | {name:4s} | {lbl:32s} -> '{txt}'")

    # Idea C: MatrixSumList de dbbi (7x13, 13x7) y faed (19x30) + AES check
    cands_aes = set()
    for s_lbl, seq, R, C in [
        ("dbbi_7x13", dbbi, 7, 13),
        ("dbbi_13x7", dbbi, 13, 7),
        ("faed_19x30", faed, 19, 30),
    ]:
        for base_off in (1, 0):  # a=1..9 vs a=0..8
            grid = [[(ord(seq[r * C + c]) - ord("a") + base_off) for c in range(C)] for r in range(R)]
            r_sums = "".join(str(sum(row)) for row in grid)
            c_sums = "".join(str(sum(grid[r][c] for r in range(R))) for c in range(C))
            cands_aes.update([r_sums, c_sums, r_sums + c_sums, c_sums + r_sums])
            # Also zero-out 'b' (value 2 or 1) in dbbi
            if "dbbi" in s_lbl:
                grid_zb = [[0 if seq[r * C + c] == "b" else (ord(seq[r * C + c]) - ord("a") + base_off) for c in range(C)] for r in range(R)]
                rz = "".join(str(sum(row)) for row in grid_zb)
                cz = "".join(str(sum(grid_zb[r][c] for r in range(R))) for c in range(C))
                cands_aes.update([rz, cz, rz + cz, cz + rz])

    cts = [
        ("salph_inner", load_ct("ct_salphaseion.txt")),
        ("p32_trailing", load_ct("ct_p32_trailing.txt")),
        ("cosmic", load_ct("ct_cosmic.txt")),
    ]
    pws = set()
    for c in cands_aes:
        b = c.encode("utf-8")
        pws.add(b)
        pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))

    aes_evals = 0
    aes_hits = 0
    for pw in sorted(pws):
        for ct_name, ct_raw in cts:
            for md in ("sha256", "md5"):
                aes_evals += 1
                res = gsmg_oracle.evaluar_candidato_aes(ct_raw, pw, md=md)
                if res:
                    aes_hits += 1
                    print(f"[HIT AES!] {ct_name} ({md}) {pw[:60]} -> {res}")

    print("\n=== RESULTADOS EXP 541 (ZERO-OUT + DEC->HEX->ASCII + MATRIXSUMLIST) ===")
    print(f"dec->hex->ascii evals: {total_dec_evals} | AES evals (MatrixSumList): {aes_evals} | AES hits: {aes_hits}")
    print(f"Tiempo: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
