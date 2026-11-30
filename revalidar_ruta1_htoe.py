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
        raw = base64.b64decode(b''.join(open(fpath, 'rb').read().split()))
        if raw.startswith(b'Salted__'):
            targets_raw[name] = raw


def build_htoe_candidates():
    # Reúne:
    # 1) Solución real de # X 2 S H 4 Y 0 Q B 15 # (S=32, H=42, Q=82, B=25) -> 51°52'28.0"N 4°24'23.2"E (SafeNet)
    # 2) Valores de Exp 12 / 124 / 185 / 349 (#FEFEFE=101010=42, B in {25, 26, -16, 16}, H in {42, -42})
    # 3) Términos de James Gates / Theory of Everything / Adinkras / Simulacra
    seeds = [
        "# X 2 32 42 4 Y 0 82 25 15 #",
        "X 2 32 42 4 Y 0 82 25 15",
        "X232424Y0822515",
        "# 51 52 28 0 Y 4 24 23 2 X #",
        "51 52 28 0 Y 4 24 23 2 X",
        "5152280Y424232X",
        "5152280424232",
        "51°52'28.0\"N 4°24'23.2\"E",
        "51°52'28.0\"N4°24'23.2\"E",
        "51.874444,4.406444",
        "SafeNet", "SafeNetTechnologies", "safenettechnologies", "Rotterdam", "rotterdam",
        "42", "101010", "FEFEFE", "fefefe", "#FEFEFE", "#fefefe",
        "theoryofeverything", "TheoryOfEverything", "theory of everything",
        "JamesGates", "jamesgates", "SylvesterJamesGates", "Adinkra", "adinkra",
        "SimulacraandSimulation", "simulacraandsimulation",
        "26", "-16", "16", "25", "82", "32", "-42",
        "82 25", "82 26", "82 -16", "32 42 82 25", "32428225",
    ]
    cands = set()
    for s in seeds:
        cands.add(s)
        cands.add(s.lower())
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add(hashlib.sha256(s.lower().encode()).hexdigest())
    return sorted(cands)


def main():
    t0 = time.time()
    cands = build_htoe_candidates()
    ops = 0
    hits = []
    valid_pad = 0
    for pw in cands:
        pwb = pw.encode('utf-8')
        for tname, ct_raw in targets_raw.items():
            salt, ct_enc = ct_raw[8:16], ct_raw[16:]
            for md in ('sha256', 'md5'):
                ops += 1
                res = go.evaluar_candidato_aes(ct_raw, pwb, md=md)
                if res is not None:
                    hits.append((tname, md, pw, res))
                    print(f"[HIT!] ({tname}, {md}) pw={pw[:60]} -> {res['tipo']}")
                k, iv = go.openssl_kdf(pwb, salt, md=md)
                pt_unp = go.unpad_pkcs7(go.decrypt_aes_cbc(ct_enc, k, iv))
                if pt_unp is not None:
                    valid_pad += 1
    print(f"=== RUTA #1 (htoe + #toe104) REVALIDADA CON gsmg_oracle.py ===")
    print(f"Llaves únicas: {len(cands)} | Ops AES: {ops} | PKCS#7 válidos: {valid_pad} (~{ops/256:.1f}) | Hits: {len(hits)} | Tiempo: {time.time()-t0:.2f}s")


if __name__ == '__main__':
    main()
