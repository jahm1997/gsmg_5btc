import base64
import hashlib
import os
import sys
import time
from Crypto.Cipher import Blowfish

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


def unpad_pkcs7_n(pt: bytes, blk: int):
    if not pt or len(pt) % blk != 0:
        return None
    p = pt[-1]
    if 1 <= p <= blk and pt[-p:] == bytes([p]) * p:
        return pt[:-p]
    return None


def eval_blowfish(ct_raw: bytes, pw_bytes: bytes, md: str, mode_name: str):
    salt = ct_raw[8:16]
    ct_enc = ct_raw[16:]
    dg = hashlib.sha256 if md == 'sha256' else hashlib.md5
    d = b''
    out = b''
    while len(out) < 24:
        d = dg(d + pw_bytes + salt).digest()
        out += d
    key, iv = out[:16], out[16:24]
    if mode_name == 'BF-CBC':
        pt_nopad = Blowfish.new(key, Blowfish.MODE_CBC, iv).decrypt(ct_enc)
    else:
        pt_nopad = Blowfish.new(key, Blowfish.MODE_ECB).decrypt(ct_enc)
    pt_unp = unpad_pkcs7_n(pt_nopad, 8)
    target = pt_unp if pt_unp is not None else pt_nopad
    r = go.racha_imprimible(target)
    if r >= 24:
        return ('BF_ASCII_TEXT', r, pt_unp is not None, target[:64])
    if pt_unp is not None and len(pt_unp) >= 32:
        for off in range(len(pt_unp) - 31):
            ok, w = go.check_secp256k1_privkey(pt_unp[off:off + 32])
            if ok:
                return ('BF_SECP256K1', w, True, pt_unp[:64])
        if len(pt_unp) == 64:
            k1 = int.from_bytes(pt_unp[:32], 'big')
            k2 = int.from_bytes(pt_unp[32:], 'big')
            for sk_bytes in (
                ((k1 + k2) % go.SECP_N).to_bytes(32, 'big'),
                (k1 ^ k2).to_bytes(32, 'big'),
            ):
                ok, w = go.check_secp256k1_privkey(sk_bytes)
                if ok:
                    return ('BF_SPLITKEY', w, True, pt_unp[:64])
    return None


def build_candidates():
    cands = []
    seen = set()

    def add(cat, pw):
        if pw and pw not in seen:
            seen.add(pw)
            cands.append((cat, pw))

    # 1. # X 2 S H 4 Y 0 Q B 15 # bajo /(aa,connected enf), /(aBa, connected enf), /(aBa, connected not enf)
    xy_pairs = [('X', 'Y'), ('', ''), ('137', '9'), ('9', '15')]
    s_vals = ['32']
    h_vals = ['-42', '-5', '-1', '42', '5']
    q_vals = ['Blowfish', 'Twofish']
    b_vals = ['-16', '25', '16']

    for x, y in xy_pairs:
        for s in s_vals:
            for h in h_vals:
                for q in q_vals:
                    for b in b_vals:
                        toks = [t for t in [x, '2', s, h, '4', y, '0', q, b, '15'] if t != '']
                        for base_toks, tag in ((toks, 'FWD'), (list(reversed(toks)), 'REVTOK')):
                            s_nosp = ''.join(base_toks)
                            s_sp = ' '.join(base_toks)
                            for variant in (
                                s_nosp,               # /(aBa, connected enf)
                                s_nosp.lower(),       # /(aa,connected enf)
                                s_sp,                 # /(aBa, connected not enf)
                                s_sp.lower(),
                                f"#{s_sp}#",
                                f"#{s_nosp}#",
                                s_nosp[::-1],         # reverse char
                                s_nosp.lower()[::-1],
                            ):
                                add(f"TOE_{tag}", variant)

    # 2. Referencias omitidas de phase3.png (James Gates, Simulacra, Overlord, Carrey, belikins, greenback)
    gates_terms = [
        "JamesGates", "jamesgates", "SylvesterJamesGates", "sylvesterjamesgates",
        "JimGates", "jimgates", "JimCarrey", "jimcarrey", "Carrey", "carrey",
        "SimulacraandSimulation", "simulacraandsimulation", "SimulacraAndSimulation",
        "OnNihilism", "onnihilism", "Baudrillard", "baudrillard",
        "Adinkra", "adinkra", "Adinkras", "adinkras", "Hamming", "hamming",
        "Overlord", "overlord", "OperationOverlord", "operationoverlord",
        "zerg", "Zerg", "belikins", "Belikins", "greenback", "Greenback",
        "theoryofeverything", "TheoryOfEverything",
    ]
    for t in gates_terms:
        add("PHASE3_OMITTED", t)

    # 3. Combinaciones básicas de las llaves conocidas para probarlas en Blowfish
    known = [
        "causality",
        "theflowerblossomsthroughwhatseemstobeaconcretesurface",
        "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
        "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
        "4794846108766549978798108108736759668lastwordsbeforearchichoiceyinyang",
        "yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang",
        "ciaobellao",
        "ourfirsthintisyourlastcommand",
    ]
    for k in known:
        add("KNOWN_BF", k)

    return cands


def main():
    t0 = time.time()
    cands = build_candidates()
    print(f"Candidatos únicos generados: {len(cands)}")

    aes_ops = 0
    bf_ops = 0
    aes_hits = []
    bf_hits = []

    for cat, pw_str in cands:
        variants = [
            ('raw', pw_str.encode('utf-8')),
            ('sha256hex', hashlib.sha256(pw_str.encode('utf-8')).hexdigest().encode('utf-8')),
        ]
        for vname, pw_bytes in variants:
            for tname, ct_raw in targets_raw.items():
                for md in ('md5', 'sha256'):
                    # AES-256-CBC via gsmg_oracle.py
                    aes_ops += 1
                    res_aes = go.evaluar_candidato_aes(ct_raw, pw_bytes, md=md)
                    if res_aes is not None:
                        aes_hits.append((cat, vname, tname, md, pw_str, res_aes))
                        print(f"[AES HIT] {cat} ({vname}, {tname}, {md}) pw={pw_str[:50]} -> {res_aes['tipo']}")

                    # Blowfish-CBC y Blowfish-ECB
                    for bmode in ('BF-CBC', 'BF-ECB'):
                        bf_ops += 1
                        res_bf = eval_blowfish(ct_raw, pw_bytes, md, bmode)
                        if res_bf is not None:
                            bf_hits.append((cat, vname, tname, md, bmode, pw_str, res_bf))
                            print(f"[BF HIT] {cat} ({vname}, {tname}, {md}, {bmode}) pw={pw_str[:50]} -> {res_bf}")

    dt = time.time() - t0
    print("\n=== RESUMEN AUDITORIA BLOWFISH + TOE + PHASE3 OMITIDOS ===")
    print(f"Candidatos únicos:   {len(cands)}")
    print(f"Operaciones AES:     {aes_ops} | Hits AES: {len(aes_hits)}")
    print(f"Operaciones BF:      {bf_ops} | Hits BF:  {len(bf_hits)}")
    print(f"Tiempo:              {dt:.2f}s")


if __name__ == '__main__':
    main()
