"""
EXP 568: 5 Vias Virgenes sobre dbbi (91) — 100% dbbi, sin fuerza bruta:
  Idea A: Trozo 0 completo (765 = 9x85, 15x51, 17x45) y mascara vertical de abba1 (104) sobre dbbi/faed
  Idea B: Return to the source codes — Book Cipher / Running Key sobre theseedisplanted.html, gsmg_home.html, script1_gsmg_home.js
  Idea C: 63 tokens (b,e) -> 19 unicos -> Isomorfismo de patron (buscado en todos los textos del puzzle) + 5/6-bit
  Idea D: S91_A/B/C en 7x13 y 13x7 ordenados/rotados por columna de dbbi + Rejilla de Cardano ('b'=25, primos=61, muros=21)
  Idea E: Decodificacion diferencial (Delta Encoding / sumas prefijas S_k mod 26, mod 95, mod 256, fila y columna)
"""

import base64
import hashlib
import time
from pathlib import Path
import gsmg_oracle

BASE_DIR = Path(__file__).resolve().parent
RAW_SOUP = (BASE_DIR / "sopa_salphaseion_cruda.txt").read_text(encoding="utf-8").strip()
P0, AGDA, CFOB, P3, P4 = RAW_SOUP.split("z")
DBBI = P0[:91]
ABBA1 = P0[91:195]
FAED = P0[195:]
assert len(P0) == 765 and len(DBBI) == 91 and len(ABBA1) == 104 and len(FAED) == 570

S91_A = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "ourfirsthintisyourlastcommand" + "enter" + "anstoo"
S91_B = "matrixsumlist" + "lastwordsbeforearchichoice" + "thispassword" + "shabefourfirsthintisyourlastcommand" + "enter"
S91_C = "matrixsumlist" + "lastwordsbeforearchichoice" + "shabef" + "ourfirsthintisyourlastcommand" + "enter" + "shabef" + "anstoo"
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"


def load_ct(name: str) -> bytes:
    return base64.b64decode(b"".join((BASE_DIR / name).read_bytes().split()))


def load_quadgrams() -> tuple[dict[str, float], float]:
    qg: dict[str, float] = {}
    with open(BASE_DIR / "quadgrams_generated.tsv", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("\t")
            if len(parts) == 2:
                qg[parts[0].upper()] = float(parts[1])
    return qg, min(qg.values()) - 1.0


QG, QG_FLOOR = load_quadgrams()


def qg_score(text: str) -> float:
    letters = "".join(c for c in text.upper() if "A" <= c <= "Z")
    if len(letters) < 4:
        return QG_FLOOR * 4
    return sum(QG.get(letters[i : i + 4], QG_FLOOR) for i in range(len(letters) - 3)) / (len(letters) - 3)


def ioc(seq) -> float:
    n = len(seq)
    if n < 2:
        return 0.0
    counts: dict = {}
    for x in seq:
        counts[x] = counts.get(x, 0) + 1
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def tokenize_be(s: str) -> list[str]:
    toks: list[str] = []
    i = 0
    while i < len(s):
        if s[i] in ("b", "e") and i + 1 < len(s):
            toks.append(s[i : i + 2])
            i += 2
        else:
            toks.append(s[i])
            i += 1
    return toks


def iso_pattern(seq) -> list[int]:
    seen: dict = {}
    out: list[int] = []
    for x in seq:
        if x not in seen:
            seen[x] = len(seen)
        out.append(seen[x])
    return out


def run_controls() -> None:
    print("=== [0] CONTROLES POSITIVOS Y ABLACION ===")
    r2 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase2.txt"), hashlib.sha256(b"causality").hexdigest().encode(), md="sha256")
    r32 = gsmg_oracle.evaluar_candidato_aes(load_ct("ct_phase32.txt"), hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode(), md="sha256")
    assert r2 and r2["racha"] == 648 and r32 and r32["racha"] == 447
    print(f"  [CTRL 1a/1b PASS] ct_phase2 racha={r2['racha']} | ct_phase32 racha={r32['racha']}")

    # Ctrl 2: Book Cipher walk on theseedisplanted.html
    html = (BASE_DIR / "theseedisplanted.html").read_text(encoding="utf-8")
    target = "salphaseion"
    steps = []
    pos = 0
    for ch in target:
        nxt = html.find(ch, pos + 1)
        steps.append(nxt - pos)
        pos = nxt
    rec = ""
    p = 0
    for st in steps:
        p += st
        rec += html[p]
    assert rec == target
    print(f"  [CTRL 2 PASS] Book cipher walk on theseedisplanted.html -> '{rec}'")

    # Ctrl 3: 63-char isomorphism match inside M91
    pat_m = iso_pattern(M91[10:73])
    found = [i for i in range(len(M91) - 62) if iso_pattern(M91[i : i + 63]) == pat_m]
    assert found == [10]
    print(f"  [CTRL 3 PASS] 63-char isomorphism pattern found at offset {found[0]} in M91")

    # Ctrl 4: Column sort of S91_A using synthetic key
    col_key = [4, 1, 6, 0, 3, 5, 2]
    orig_col = list("salphas")
    enc_col = [orig_col[i] for i in sorted(range(7), key=lambda r: (col_key[r], r))]
    inv = [0] * 7
    for pos_i, orig_r in enumerate(sorted(range(7), key=lambda r: (col_key[r], r))):
        inv[orig_r] = enc_col[pos_i]
    assert "".join(inv) == "salphas"
    print("  [CTRL 4 PASS] Column sort/un-sort roundtrip exact: 'salphas'")

    # Ctrl 5: Delta encoding roundtrip mod 26
    plain = "salphaseion"
    pnums = [ord(c) - 97 for c in plain]
    deltas = [pnums[0]] + [(pnums[i] - pnums[i - 1]) % 26 for i in range(1, len(pnums))]
    acc = 0
    rec_d = []
    for d in deltas:
        acc = (acc + d) % 26
        rec_d.append(chr(97 + acc))
    assert "".join(rec_d) == plain
    print(f"  [CTRL 5 PASS] Delta prefix-sum roundtrip mod 26 -> '{''.join(rec_d)}'")

    # Abl 1: Mutating 1 token breaks isomorphism match
    pat_bad = list(pat_m)
    pat_bad[5] = (pat_bad[5] + 1) % 19
    assert [i for i in range(len(M91) - 62) if iso_pattern(M91[i : i + 63]) == pat_bad] == []
    print("  [ABL 1 PASS] Mutar 1 simbolo en patron isomorfismo destruye el match (1 -> 0)")


def idea_a_765(cands: set[str]) -> None:
    print("\n=== [IDEA A] TROZO 0 (765 = 9x85, 15x51, 17x45): POSICION Y MASCARA DE abba1 (104) ===")
    for rows, cols in [(9, 85), (15, 51), (17, 45)]:
        grid = [P0[r * cols : (r + 1) * cols] for r in range(rows)]
        a_coords = [(i // cols, i % cols) for i in range(91, 195)]
        r_start, c_start = a_coords[0]
        r_end, c_end = a_coords[-1]
        a_cols_a = {c for idx, (_, c) in enumerate(a_coords) if ABBA1[idx] == "a"}
        a_cols_b = {c for idx, (_, c) in enumerate(a_coords) if ABBA1[idx] == "b"}
        # Extract dbbi & faed cells falling in columns where abba1 is 'a' vs 'b' (or matching exact cell mask)
        db_mask_a = "".join(P0[i] for i in range(91) if (i % cols) in a_cols_a)
        db_mask_b = "".join(P0[i] for i in range(91) if (i % cols) in a_cols_b)
        # Vertical overlap specifically in columns spanned by abba1
        span_cols = [c for c in range(cols) if any(cc == c for _, cc in a_coords)]
        col_overlaps_a = "".join(grid[0][c] for c in range(cols) if c < 91 and any(P0[91 + k] == "a" for k in range(104) if (91 + k) % cols == c))
        col_overlaps_b = "".join(grid[0][c] for c in range(cols) if c < 91 and any(P0[91 + k] == "b" for k in range(104) if (91 + k) % cols == c))
        print(f"  [{rows}x{cols}] abba1: ({r_start},{c_start})..({r_end},{c_end}) | cols cubiertas={len(span_cols)}/{cols}")
        print(f"    dbbi en cols(abba1=='a') [{len(db_mask_a)}c, IoC={ioc(db_mask_a):.4f}]: {db_mask_a}")
        print(f"    dbbi en cols(abba1=='b') [{len(db_mask_b)}c, IoC={ioc(db_mask_b):.4f}]: {db_mask_b}")
        print(f"    R0 en cols con 'a'={col_overlaps_a} | R0 en cols con 'b'={col_overlaps_b}")
        # Also test direct XOR-like vertical pairing: row above abba1 vs row below abba1
        cands.update([db_mask_a, db_mask_b])
    # Exact 765-cell 9x85: check distribution of 'a..i' per row (rows 0..8)
    print("  [9x85] Conteo de 'b' por fila (0..8):", [P0[r * 85 : (r + 1) * 85].count("b") for r in range(9)])
    print("  [15x51] Conteo de 'b' por fila (0..14):", [P0[r * 51 : (r + 1) * 51].count("b") for r in range(15)])


def idea_b_source_book(cands: set[str]) -> None:
    print("\n=== [IDEA B] RETURN TO THE SOURCE CODES: BOOK CIPHER / RUNNING KEY ===")
    d19 = [ord(c) - 96 for c in DBBI]
    d08 = [ord(c) - 97 for c in DBBI]
    toks63 = tokenize_be(DBBI)
    tok_vals = [len(t) * 10 + (ord(t[-1]) - 96) for t in toks63]

    sources = [
        ("theseedisplanted.html", (BASE_DIR / "theseedisplanted.html").read_text(encoding="utf-8")),
        ("script1_gsmg_home.js", (BASE_DIR / "script1_gsmg_home.js").read_text(encoding="utf-8")),
        ("gsmg_home.html", (BASE_DIR / "gsmg_home.html").read_text(encoding="utf-8")),
    ]
    for name, txt in sources:
        n = len(txt)
        # 1) Cumulative walk 1..9 and 0..8
        for label, steps in [("step_1..9", d19), ("step_0..8", d08), ("step_tok63", tok_vals)]:
            for start in [0, 1]:
                pos = start
                out = []
                for s in steps:
                    pos = (pos + s) % n
                    out.append(txt[pos])
                s_out = "".join(out)
                sc = qg_score(s_out)
                cands.add(s_out)
                print(f"  [{name} | {label} s={start}] QG={sc:.3f} -> {repr(s_out[:72])}")

        # 2) Direct 1..9 & 0..8 running key on first 91 alphanumeric chars of source
        alnum = "".join(c.lower() for c in txt if c.isalpha())
        if len(alnum) >= 91:
            for op_name, fn in [("sub_1..9", lambda a, b: (a - b) % 26), ("add_1..9", lambda a, b: (a + b) % 26), ("sub_0..8", lambda a, b: (a - b + 1) % 26)]:
                res = "".join(chr(97 + fn(ord(alnum[i]) - 97, d19[i])) for i in range(91))
                sc = qg_score(res)
                cands.add(res)
                print(f"  [{name} alpha91 | {op_name}] QG={sc:.3f} -> {res}")


def idea_c_tokens63(cands: set[str]) -> None:
    print("\n=== [IDEA C] 63 TOKENS DE dbbi (19 UNICOS) -> ISOMORFISMO & 5/6-BIT ===")
    toks63 = tokenize_be(DBBI)
    assert len(toks63) == 63 and len(set(toks63)) == 19
    pat_fwd = iso_pattern(toks63)
    pat_rev = iso_pattern(toks63[::-1])
    print(f"  Tokens63 ({len(toks63)}, {len(set(toks63))} unicos): {' '.join(toks63)}")
    print(f"  Patron isomorfismo (A..S): {''.join(chr(65 + x) for x in pat_fwd)}")

    # Search all puzzle plaintexts for exact 63-char isomorphism or longest partial isomorphism match
    corpus_files = [
        ("M91", M91),
        ("S91_A", S91_A),
        ("S91_B", S91_B),
        ("S91_C", S91_C),
        ("theseedisplanted.html", (BASE_DIR / "theseedisplanted.html").read_text(encoding="utf-8").lower()),
        ("hj_docs_WALKTHROUGH.md", (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8", errors="ignore").lower()),
        ("gsmg_repo/README.md", (BASE_DIR / "gsmg_repo/README.md").read_text(encoding="utf-8", errors="ignore").lower()),
    ]
    for cname, ctext in corpus_files:
        clean = "".join(c for c in ctext if "a" <= c <= "z")
        exact = [i for i in range(max(0, len(clean) - 62)) if iso_pattern(clean[i : i + 63]) in (pat_fwd, pat_rev)]
        best_pref = 0
        best_off = -1
        for i in range(max(0, len(clean) - 20)):
            # check longest prefix match >= 10
            m1, m2 = {}, {}
            k = 0
            while i + k < len(clean) and k < 63:
                tc, cc = toks63[k], clean[i + k]
                if tc in m1 and m1[tc] != cc:
                    break
                if cc in m2 and m2[cc] != tc:
                    break
                m1[tc] = cc
                m2[cc] = tc
                k += 1
            if k > best_pref:
                best_pref = k
                best_off = i
        print(f"  [Corpus {cname} ({len(clean)} a..z)] exact63={len(exact)} | max_pref_iso={best_pref}/63 @ off={best_off}: '{clean[best_off:best_off+best_pref]}'")

    # 5-bit (315 bits -> 39B) and 6-bit (378 bits -> 47B / Base64) under 3 orderings of the 19 tokens
    order_first = list(dict.fromkeys(toks63))
    order_alpha = sorted(set(toks63))
    order_freq = [k for k, _ in sorted({t: toks63.count(t) for t in set(toks63)}.items(), key=lambda kv: (-kv[1], kv[0]))]
    for oname, ord_list in [("first_app", order_first), ("alpha", order_alpha), ("freq_desc", order_freq)]:
        idx_map = {t: i for i, t in enumerate(ord_list)}
        vals = [idx_map[t] for t in toks63]
        for bits in (5, 6):
            bs_str = "".join(f"{v:0{bits}b}" for v in vals)
            out_bytes = bytes(int(bs_str[i : i + 8], 2) for i in range(0, len(bs_str) - 7, 8))
            pr = sum(32 <= b <= 126 for b in out_bytes) / len(out_bytes)
            print(f"  [{bits}-bit | {oname}] {len(out_bytes)}B pr={pr*100:.1f}% -> {out_bytes}")
            if bits == 6:
                b64_alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
                b64_s = "".join(b64_alpha[v] for v in vals)
                print(f"  [Base64-idx | {oname}] -> {b64_s}")
                cands.add(b64_s)


def idea_d_s91_grid(cands: set[str]) -> None:
    print("\n=== [IDEA D] S91_A/B/C EN 7x13 Y 13x7 ORDENADO/ROTADO POR dbbi + REJILLA DE CARDANO ===")
    d_vals = [ord(c) - 96 for c in DBBI]
    for sname, s91 in [("S91_A", S91_A), ("S91_B", S91_B), ("S91_C", S91_C)]:
        # 1) Cardano grille masks (both linear and 7x13 col-major)
        ext_b = "".join(s91[i] for i in range(91) if DBBI[i] == "b")
        ext_notb = "".join(s91[i] for i in range(91) if DBBI[i] != "b")
        ext_prime = "".join(s91[i] for i in range(91) if DBBI[i] in ("b", "c", "e", "g"))
        ext_walls = "".join(s91[r * 13 + c] for r in range(7) for c in (4, 6, 10))
        # 2) Column-sort of 7x13 S91 by dbbi[:, c]
        sorted_cols = []
        inv_cols = []
        shifted_cols = []
        for c in range(13):
            col_s = [s91[r * 13 + c] for r in range(7)]
            col_d = [d_vals[r * 13 + c] for r in range(7)]
            perm = sorted(range(7), key=lambda r: (col_d[r], r))
            sorted_cols.append([col_s[r] for r in perm])
            inv_col = [""] * 7
            for p_i, orig_r in enumerate(perm):
                inv_col[orig_r] = col_s[p_i]
            inv_cols.append(inv_col)
            sh = sum(col_d) % 7
            shifted_cols.append([col_s[(r + sh) % 7] for r in range(7)])
        s_sort = "".join(sorted_cols[c][r] for r in range(7) for c in range(13))
        s_inv = "".join(inv_cols[c][r] for r in range(7) for c in range(13))
        s_shift = "".join(shifted_cols[c][r] for r in range(7) for c in range(13))

        print(f"  [{sname}]")
        print(f"    Cardano 'b' (25c)  [QG={qg_score(ext_b):.3f}]: {ext_b}")
        print(f"    Cardano walls (21c)[QG={qg_score(ext_walls):.3f}]: {ext_walls}")
        print(f"    Cardano primes(61c)[QG={qg_score(ext_prime):.3f}]: {ext_prime}")
        print(f"    Cardano !='b' (66c)[QG={qg_score(ext_notb):.3f}]: {ext_notb}")
        print(f"    Col-Sort 7x13      [QG={qg_score(s_sort):.3f}]: {s_sort}")
        print(f"    Col-InvSort 7x13   [QG={qg_score(s_inv):.3f}]: {s_inv}")
        print(f"    Col-Shift sum%7    [QG={qg_score(s_shift):.3f}]: {s_shift}")
        cands.update([ext_b, ext_walls, ext_prime, ext_notb, s_sort, s_inv, s_shift])


def idea_e_delta(cands: set[str]) -> None:
    print("\n=== [IDEA E] DECODIFICACION DIFERENCIAL (DELTA ENCODING / SUMAS PREFIJAS S_k) ===")
    d19 = [ord(c) - 96 for c in DBBI]
    d08 = [ord(c) - 97 for c in DBBI]
    orders = [
        ("row_7x13", list(range(91))),
        ("col_7x13", [r * 13 + c for c in range(13) for r in range(7)]),
        ("row_7x13_rev", list(range(90, -1, -1))),
        ("col_7x13_rev", [r * 13 + c for c in range(12, -1, -1) for r in range(6, -1, -1)]),
    ]
    for oname, idxs in orders:
        for dname, base_arr in [("1..9", d19), ("0..8", d08)]:
            seq = [base_arr[i] for i in idxs]
            pref = []
            acc = 0
            for v in seq:
                acc += v
                pref.append(acc)
            # Best mod 26 shift
            best_sh = max(
                ((qg_score("".join(chr(97 + (p + sh) % 26) for p in pref)), sh, "".join(chr(97 + (p + sh) % 26) for p in pref)) for sh in range(26)),
                key=lambda x: x[0],
            )
            # Negative / alternating delta
            alt_pref = []
            acc2 = 0
            for k, v in enumerate(seq):
                acc2 += v if k % 2 == 0 else -v
                alt_pref.append(acc2)
            best_alt = max(
                ((qg_score("".join(chr(97 + (p + sh) % 26) for p in alt_pref)), sh, "".join(chr(97 + (p + sh) % 26) for p in alt_pref)) for sh in range(26)),
                key=lambda x: x[0],
            )
            s95 = "".join(chr(32 + (p % 95)) for p in pref)
            print(f"  [{oname} | {dname}] sum={pref[-1]} | mod26(sh={best_sh[1]:2d}) QG={best_sh[0]:.3f}: {best_sh[2]}")
            print(f"    alt_mod26(sh={best_alt[1]:2d}) QG={best_alt[0]:.3f}: {best_alt[2]} | mod95: {s95[:50]}...")
            cands.update([best_sh[2], best_alt[2], s95])

    # Column-wise prefix sums (7 rows per col)
    for dname, base_arr in [("1..9", d19), ("0..8", d08)]:
        col_pref = []
        for r in range(7):
            for c in range(13):
                col_pref.append(sum(base_arr[i * 13 + c] for i in range(r + 1)))
        best_col = max(
            ((qg_score("".join(chr(97 + (p + sh) % 26) for p in col_pref)), sh, "".join(chr(97 + (p + sh) % 26) for p in col_pref)) for sh in range(26)),
            key=lambda x: x[0],
        )
        print(f"  [col_wise_prefix | {dname}] mod26(sh={best_col[1]:2d}) QG={best_col[0]:.3f}: {best_col[2]}")
        cands.add(best_col[2])


def eval_oracle(cands: set[str]) -> int:
    cts = [(n, load_ct(n)) for n in ("ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt")]
    pws: set[bytes] = set()
    for c in cands:
        if not c:
            continue
        for v in (c, c.lower(), c.upper()):
            b = v.encode("utf-8", errors="ignore")
            pws.add(b)
            pws.add(hashlib.sha256(b).hexdigest().encode("ascii"))
    hits = 0
    for pw in sorted(pws):
        for cname, ct in cts:
            for md in ("sha256", "md5"):
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res:
                    hits += 1
                    print(f"  [ORACLE HIT!] {cname} {md} pw={pw[:48]} -> {res}")
    print(f"\n=== [ORACLE] Passphrases={len(pws)} | Evals={len(pws)*len(cts)*2} | Hits={hits} ===")
    return hits


def main() -> None:
    t0 = time.time()
    print("Hola jahm1997!")
    run_controls()
    cands: set[str] = set()
    idea_a_765(cands)
    idea_b_source_book(cands)
    idea_c_tokens63(cands)
    idea_d_s91_grid(cands)
    idea_e_delta(cands)
    eval_oracle(cands)
    print(f"Elapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
