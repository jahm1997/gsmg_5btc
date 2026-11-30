import base64
import hashlib
import os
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

MATRIXSUMLIST = "6108766549978798108108736759668"
SUB_TRANS = str.maketrans('abcdefghio', '1234567890')


def build_candidates():
    cands = []
    seen = set()

    def add(cat, pw):
        if pw and pw not in seen:
            seen.add(pw)
            cands.append((cat, pw))

    # 1. URL secreta de Fase 2
    url_slug = "choiceisanillusioncreatedbetweenthosewithpowerandthosewithoutaveryspecialdessertiwroteitmyself"
    url_parts = [
        url_slug,
        f"https://gsmg.io/{url_slug}",
        f"gsmg.io/{url_slug}",
        "averyspecialdessertiwroteitmyself",
        "iwroteitmyself",
        "choiceisanillusioncreatedbetweenthosewithpowerandthosewithout",
        "choiceisanillusion",
        "choice",
    ]
    for p in url_parts:
        add("URL_F2_DIRECT", p)

    ybp_opts = ["479484", "659338", "338659", "287635521222271528866339", ""]
    yy_opts = [
        "", "yinyang", "44353544", "8686", "8685",
        "5876564378776778597535657667", "7467768954666564646797774775",
    ]
    for ybp in ybp_opts:
        for lwa in url_parts[:5]:
            for ciao in ("ciaobellao", "CIAOBELLAO", ""):
                for yy in yy_opts:
                    add("COSMIC_URL_F2", f"{ybp}{MATRIXSUMLIST}{lwa}{ciao}{yy}")
                    add("COSMIC_URL_F2_ORDER2", f"{ybp}{MATRIXSUMLIST}{ciao}{lwa}{yy}")

    # 2. FEN original antes del movimiento budista + jugada
    fen_init = "B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1"
    fen_after = "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1"
    moves = ["Rc6", "R6c6", "Rg6-c6", "Rg6c6", "g6c6", "Rc6+", "buddhist"]
    add("FEN_INIT", fen_init)
    add("FEN_INIT_NOSP", fen_init.replace(" ", ""))
    for mv in moves:
        add("FEN_MOVE", mv)
        add("FEN_MOVE", f"{fen_init}{mv}")
        add("FEN_MOVE", f"{fen_init} {mv}")
        add("FEN_MOVE", f"{fen_after}{mv}")
        add("FEN_MOVE", f"{fen_init}{fen_after}")

    # 3. Regla Substitute('abcdefghio', '1234567890') sobre salph_inner wrapper
    wrapper_strs = [
        "anstoo",
        "shabef",
        "ourfirsthintisyourlastcommand",
        "shabefourfirsthintisyourlastcommand",
        "shabefanstoo",
        "thispassword",
        "enter",
        "thispasswordshabefourfirsthintisyourlastcommand",
        "entershabefanstoo",
    ]
    for w in wrapper_strs:
        t = w.translate(SUB_TRANS)
        add("SUB_1234567890", t)
    for extra in [
        "1nst00", "anst00", "sha2561nst00", "sha256anst00",
        "sha256" + "ourfirsthintisyourlastcommand".translate(SUB_TRANS),
        "WARNING: carrier anomaly", "WARNING: carrier anomaly ",
        "Trace program: running", "Trace program: running ",
        "theseedisplanted", "gsmg.io/theseedisplanted",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "HASHTHETEXT",
    ]:
        add("WRAPPER_HINT", extra)
        add("WRAPPER_HINT_T", extra.translate(SUB_TRANS))

    # 4. 3 Acertijos no consumidos de phase2.txt (# X 2 S H 4 Y 0 Q B 15 #, worst gear = Reverse, eps3.4)
    toe_tokens_sets = [
        ("S32_H-42_Qblow_B-16", ["X", "2", "32", "-42", "4", "Y", "0", "Blowfish", "-16", "15"]),
        ("S32_H-42_Qblow_B25", ["X", "2", "32", "-42", "4", "Y", "0", "Blowfish", "25", "15"]),
        ("S32_H-5_Qblow_B-16", ["X", "2", "32", "-5", "4", "Y", "0", "Blowfish", "-16", "15"]),
        ("S32_H-5_Qblow_B25", ["X", "2", "32", "-5", "4", "Y", "0", "Blowfish", "25", "15"]),
        ("RAW_TOE", ["X", "2", "S", "H", "4", "Y", "0", "Q", "B", "15"]),
    ]
    ep_parts = [
        "",
        "eps3.4_runtime-error.r00",
        "eps3.4_runtime-error.r00.",
        "PhillipPrice",
        "phillipprice",
        "AngelaMoss",
        "angelamoss",
        "reverse",
        "R",
    ]
    for tname, toks in toe_tokens_sets:
        fwd = "".join(toks)
        rev_tok = "".join(reversed(toks))
        rev_chr = fwd[::-1]
        for s_val in (fwd, rev_tok, rev_chr, " ".join(toks), " ".join(reversed(toks))):
            for ep in ep_parts:
                add(f"TOE_{tname}", f"{s_val}{ep}")
                if ep:
                    add(f"TOE_{tname}", f"{ep}{s_val}")

    return cands


def main():
    t0 = time.time()
    cands = build_candidates()
    print(f"Candidatos únicos generados: {len(cands)}")

    total_ops = 0
    valid_pkcs7 = 0
    pad16_count = 0
    len64_unpadded = 0
    oracle_hits = []
    split_hits = []

    for cat, pw_str in cands:
        variants = [
            ('raw', pw_str.encode('utf-8')),
            ('sha256hex', hashlib.sha256(pw_str.encode('utf-8')).hexdigest().encode('utf-8')),
        ]
        for vname, pw_bytes in variants:
            for tname, ct_raw in targets_raw.items():
                salt = ct_raw[8:16]
                ct_enc = ct_raw[16:]
                for md in ('md5', 'sha256'):
                    total_ops += 1
                    res = go.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                    if res is not None:
                        oracle_hits.append((cat, vname, tname, md, pw_str, res))
                        print(f"[ORACLE HIT] {cat} ({vname}, {tname}, {md}) pw={pw_str[:60]} -> {res['tipo']} | pt[:48]={res['pt'][:48]!r}")

                    key, iv = go.openssl_kdf(pw_bytes, salt, md=md)
                    pt_nopad = go.decrypt_aes_cbc(ct_enc, key, iv)
                    pt_unp = go.unpad_pkcs7(pt_nopad)
                    if pt_unp is not None:
                        valid_pkcs7 += 1
                        if pt_nopad[-1] == 16:
                            pad16_count += 1
                        if len(pt_unp) == 64:
                            len64_unpadded += 1
                            k1 = int.from_bytes(pt_unp[:32], 'big')
                            k2 = int.from_bytes(pt_unp[32:], 'big')
                            for sk_name, sk_bytes in (
                                ('k1+k2', ((k1 + k2) % go.SECP_N).to_bytes(32, 'big')),
                                ('k1^k2', (k1 ^ k2).to_bytes(32, 'big')),
                            ):
                                ok, w = go.check_secp256k1_privkey(sk_bytes)
                                if ok:
                                    split_hits.append((cat, vname, tname, md, sk_name, w, pw_str))
                                    print(f"[SPLIT-KEY HIT!] {cat} ({vname}, {tname}, {md}) {sk_name} -> {w}")

    dt = time.time() - t0
    print("\n=== RESUMEN AUDITORIA HALLAZGOS README (TERRENO v8) ===")
    print(f"Candidatos únicos:       {len(cands)}")
    print(f"Operaciones AES totales: {total_ops}")
    print(f"Padding PKCS#7 válido:   {valid_pkcs7} (esperado aleatorio ~{total_ops/256:.1f})")
    print(f"Padding == 16 (0x10x16): {pad16_count}")
    print(f"Unpadded == 64 bytes:    {len64_unpadded}")
    print(f"Hits gsmg_oracle.py:     {len(oracle_hits)}")
    print(f"Hits Split-Key 64B:      {len(split_hits)}")
    print(f"Tiempo:                  {dt:.2f}s")


if __name__ == '__main__':
    main()
