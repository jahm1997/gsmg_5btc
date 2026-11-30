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
    ('urlblob', 'ct_urlblob.txt'),
]:
    fpath = os.path.join(BASE_DIR, fname)
    if os.path.exists(fpath):
        with open(fpath, 'rb') as f:
            raw = base64.b64decode(b''.join(f.read().split()))
            if raw.startswith(b'Salted__'):
                targets_raw[name] = raw

MATRIXSUMLIST = "6108766549978798108108736759668"


def build_candidates():
    cands = []
    seen = set()

    def add(cat, pw):
        if pw and pw not in seen:
            seen.add(pw)
            cands.append((cat, pw))

    # 1. Solución real de # X 2 S H 4 Y 0 Q B 15 # (S=32, H=42, Q=82, B=25)
    coord_seeds = [
        "# X 2 32 42 4 Y 0 82 25 15 #",
        "X 2 32 42 4 Y 0 82 25 15",
        "#X232424Y0822515#",
        "X232424Y0822515",
        "# 51 52 28 0 Y 4 24 23 2 X #",
        "51 52 28 0 Y 4 24 23 2 X",
        "#5152280Y424232X#",
        "5152280Y424232X",
        "5152280424232",
        "515228N42423E",
        "5152280N424232E",
        "51°52'28.0\"N4°24'23.2\"E",
        "51°52'28.0\"N 4°24'23.2\"E",
        "51°52'28\"N4°24'23\"E",
        "51°52'28\"N 4°24'23\"E",
        "51.874444,4.406444",
        "51.874444, 4.406444",
        "SafeNetTechnologies",
        "safenettechnologies",
        "Safenet",
        "SafeNet",
        "Rotterdam",
        "rotterdam",
    ]
    for s in coord_seeds:
        add("COORDS_DIRECT", s)
        add("COORDS_LOWER", s.lower())

    # Cruce de coordenadas reales en Receta Cósmica y con respuestas de Fase 2 / 3.2
    ybp_opts = ["479484", "659338", "338659", "287635521222271528866339", ""]
    yy_opts = ["", "yinyang", "44353544", "8686", "8685"]
    for c in ["5152280424232", "5152280Y424232X", "X232424Y0822515", "515228N42423E"]:
        for ybp in ybp_opts:
            for ciao in ("ciaobellao", "CIAOBELLAO", ""):
                for yy in yy_opts:
                    add("COSMIC_COORDS", f"{ybp}{MATRIXSUMLIST}{c}{ciao}{yy}")
                    add("COSMIC_COORDS", f"{ybp}{MATRIXSUMLIST}{ciao}{c}{yy}")

    # 2. "Give yourself yourself" (#66961) y datos de WALKTHROUGH.md (Phase 0 / app.js.map / CREATOR-LOG)
    wt_seeds = [
        "thispassword",
        "ciaobellao",
        "CIAOBELLAO",
        "yourself",
        "self",
        "you",
        "lastwordsbeforearchichoice",
        "matrixsumlist",
        "yellowblueprimes",
        "yinyang",
        "enter",
        "ourfirsthintisyourlastcommand",
        "fourfirsthintisyourlastcommand",
        "givetit",
        "giveit=givetit",
        "giveitgivetit",
        "GSMG MEGANIGMA || 5 BTC",
        "GSMGMEGANIGMA5BTC",
        "follow_the_white_rabbit.png",
        "follow_the_white_rabbit",
        "followthewhiterabbit",
        "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
        "the entireness of yourself self",
        "theentirenessofyourselfself",
        "yourselfself",
        "yourselfyourself",
        "youyou",
        "Roses are White but often Red",
    ]
    for s in wt_seeds:
        add("WT_SINGLE", s)
        add("WT_DOUBLE", s + s)

    return cands


def main():
    t0 = time.time()
    cands = build_candidates()
    print(f"Targets cargados: {list(targets_raw.keys())}")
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
    print("\n=== RESUMEN AUDITORIA WALKTHROUGH COORDS + YOURSELF ===")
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
