import base64
import hashlib
import itertools
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gsmg_oracle as go

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

targets_raw = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
]:
    with open(os.path.join(BASE_DIR, fname), 'rb') as f:
        targets_raw[name] = base64.b64decode(b''.join(f.read().split()))


def eval_batch(exp_name, passphrases_bytes):
    ops = 0
    hits = []
    for pw_bytes in passphrases_bytes:
        for tname, ct_raw in targets_raw.items():
            for md in ('sha256', 'md5'):
                ops += 1
                res = go.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                if res is not None:
                    hits.append((exp_name, tname, md, pw_bytes[:60], res))
                    print(f"[HIT! {exp_name}] ({tname}, {md}) pw={pw_bytes[:60]} -> {res['tipo']} | {res['pt'][:60]!r}")
    print(f"  {exp_name}: {len(passphrases_bytes)} llaves únicas | {ops} ops AES | Hits: {len(hits)}")
    return ops, hits


def build_exp134():
    d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
    dbbi, abba1, faed = d["dbbi"], d["abba1"], d["faed"]
    seg1 = "agdafaoaheieecgghgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    seg2 = "cfobfdhgdobdgooiigdocadoofidh"
    frase = "shabefourfirsthintisyourlastcommand"
    soup_variants = {
        "sopa_completa": dbbi + abba1 + faed + "z" + seg1 + "z" + seg2 + "z" + frase,
        "sopa_sin_z": dbbi + abba1 + faed + seg1 + seg2 + frase,
        "sopa_decodificada": "matrixsumlistlastwordsbeforearchichoicethispassword" + frase,
        "sopa_decodificada2": dbbi + "matrixsumlist" + faed + "lastwordsbeforearchichoice" + "thispassword" + frase,
        "frase": frase,
        "frase_sola": "ourfirsthintisyourlastcommand",
    }

    def norm(s, mode):
        if mode == "raw": return s
        if mode == "lower": return s.lower()
        if mode == "upper": return s.upper()
        if mode == "alnum_lower": return re.sub(r'[^a-z0-9]', '', s.lower())
        if mode == "alnum_upper": return re.sub(r'[^A-Z0-9]', '', s.upper())
        if mode == "letters_lower": return re.sub(r'[^a-z]', '', s.lower())
        if mode == "z_removed": return s.replace("z", "")
        return s

    pws = set()
    for s in soup_variants.values():
        for mode in ("raw", "lower", "upper", "alnum_lower", "alnum_upper", "letters_lower", "z_removed"):
            t = norm(s, mode)
            if t:
                pws.add(t.encode())
                pws.add(hashlib.sha256(t.encode()).hexdigest().encode())

    V = {chr(ord('a') + i): i + 1 for i in range(9)}
    vals = [V[c] for c in dbbi]
    prod = 1
    for v in vals:
        prod = (prod * v) % 1000000007
    num_cands = [
        str(sum(vals)),
        ''.join(str(v) for v in vals),
        ''.join(str(v % 2) for v in vals),
        str(sum(1 for v in vals if v in (2, 3, 5, 7))),
        str(prod),
        str(sum(v for v in vals if v % 2 == 0)),
        str(sum(v for v in vals if v % 2 == 1)),
        str(len(dbbi)),
    ]
    yb_variants = ["72331477179103127151167191", "BYYYBBBYBBB", "0x776", "23571113171923"] + num_cands
    ml_variants = ["6108766549978798108108736759668", "610876654997879"]
    lw_variants = ["lastwordsbeforearchichoice", "theone"]
    for yb in yb_variants:
        for ml in ml_variants:
            for lw in lw_variants:
                for yy in ("thispassword", "enter", "yinyang", "anstoo"):
                    for order in itertools.permutations([yb, ml, lw, yy]):
                        c = "".join(order)
                        pws.add(c.encode())
                        pws.add(hashlib.sha256(c.encode()).hexdigest().encode())
    return list(pws)


def build_exp163():
    first_hints = [
        "479484", "479_484", "Yellow has a number and so does blue",
        "yellow has a number and so does blue", "yellowhasanumberandsodoesblue",
        "theseedisplanted", "The seed is planted when opposites attract",
        "theseedisplantedwhenoppositesattract",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "Roses are white but often red, yellow has a number and so does blue, go back to the first puzzle piece without further ado.",
        "Roses are white but often red", "roses are white but often red", "rosesarewhitebutoftenred",
    ]
    last_commands = [
        "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
        "HASHTHETEXT", "hashthetext",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    ]
    answers = [
        "", "ciaobellao", "ciao bella o", "theone",
        "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
        "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
        "halfandbetterhalf", "half and better half", "causality",
    ]
    enters = ["", "\n", "\r\n", " ", "_", "enter"]
    raw_c = set()
    for fh in first_hints:
        fh_sha = hashlib.sha256(fh.encode()).hexdigest()
        for lc in last_commands:
            lc_sha = hashlib.sha256(lc.encode()).hexdigest()
            for ent in enters:
                for ans in answers:
                    ans_sha = hashlib.sha256(ans.encode()).hexdigest() if ans else ""
                    suf = f"{ent}{ans}" if ans else ""
                    raw_c.add(f"{fh}{ent}{lc}{suf}")
                    raw_c.add(f"{fh_sha}{ent}{lc}{suf}")
                    raw_c.add(f"{fh_sha}{ent}{lc_sha}{suf}")
                    raw_c.add(f"{fh}{ent}{lc_sha}{suf}")
                    if ans:
                        raw_c.add(f"{fh_sha}{ent}{lc_sha}{ent}{ans_sha}")
                        raw_c.add(f"{fh}{ent}{lc}{ent}{ans_sha}")
    pws = set()
    for c in raw_c:
        cb = c.encode()
        pws.add(cb)
        hx = hashlib.sha256(cb).hexdigest()
        pws.add(hx.encode())
        pws.add(hx.upper().encode())
    return list(pws)


def build_exp124_349_corregido():
    # Reemplaza H=-42/X=137/-104 por la solución real de Fase 2 (S=32, H=42, Q=82, B=25 -> 51°52'28.0"N 4°24'23.2"E)
    real_toe = [
        "5152280424232", "5152280Y424232X", "#5152280Y424232X#",
        "# 51 52 28 0 Y 4 24 23 2 X #", "X232424Y0822515", "# X 2 32 42 4 Y 0 82 25 15 #",
        "51°52'28.0\"N4°24'23.2\"E", "51°52'28.0\"N 4°24'23.2\"E",
        "51.874444,4.406444", "SafeNet", "SafeNetTechnologies", "Rotterdam",
    ]
    lucy_124 = [
        "", "Lucy", "lucy", "BetterHalf", "betterhalf",
        "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "JeroenBogers", "Salvation", "NOTE B", "noteb",
    ]
    msl = "6108766549978798108108736759668"
    pws = set()
    for t in real_toe:
        for l in lucy_124:
            for comb in (f"{t}{l}", f"{l}{t}", f"{t}_{l}"):
                pws.add(comb.encode())
                pws.add(hashlib.sha256(comb.encode()).hexdigest().encode())
        # Cruce con ingredientes canónicos (Exp 349 corregido)
        for ybp in ("479484", "659338", ""):
            for ciao in ("ciaobellao", "CIAOBELLAO", ""):
                c = f"{ybp}{msl}{t}{ciao}"
                pws.add(c.encode())
                pws.add(hashlib.sha256(c.encode()).hexdigest().encode())
    return list(pws)


def main():
    t0 = time.time()
    tot_ops = 0
    all_hits = []
    for name, builder in [
        ("EXP 134 (sopa+dbbi)", build_exp134),
        ("EXP 163 (shabef..anstoo)", build_exp163),
        ("EXP 124/349 CORREGIDO (coords 51°52'28.0\"N)", build_exp124_349_corregido),
    ]:
        print(f"\n=== Revalidando {name} ===")
        pws = builder()
        ops, hits = eval_batch(name, pws)
        tot_ops += ops
        all_hits.extend(hits)
    print(f"\n=== TOTAL LOTE 1: {tot_ops} ops AES en {time.time()-t0:.2f}s | Hits: {len(all_hits)} ===")


if __name__ == '__main__':
    main()
