import base64
import hashlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gsmg_oracle as go
import audit_digitos_directos_zeroed_out as v7

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

targets_raw = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
]:
    with open(os.path.join(BASE_DIR, fname), 'rb') as f:
        targets_raw[name] = base64.b64decode(b''.join(f.read().split()))


def rebuild_passphrases():
    uniq_ybp = {}
    for k, v in v7.ybp_candidates.items():
        if v not in uniq_ybp.values():
            uniq_ybp[k] = v

    uniq_yy = {}
    for k, v in v7.yy_candidates.items():
        if v not in uniq_yy.values():
            uniq_yy[k] = v

    pws = []
    seen = set()

    def add_pw(label, pw):
        if pw not in seen:
            seen.add(pw)
            pws.append((label, pw))

    for k, v in uniq_ybp.items():
        add_pw(f"INDIV_YBP:{k}", v)
    for k, v in uniq_yy.items():
        if v:
            add_pw(f"INDIV_YY:{k}", v)
    for yk, yv in uniq_ybp.items():
        for yyk, yyv in uniq_yy.items():
            for ciao in ('ciaobellao', 'CIAOBELLAO'):
                add_pw(f"COSMIC:{yk}+{yyk}+{ciao}", f"{yv}{v7.MATRIXSUMLIST}{ciao}{yyv}")
    return pws


def main():
    t0 = time.time()
    pws = rebuild_passphrases()
    print(f"Llaves únicas reconstruidas: {len(pws)}")

    total_ops = 0
    valid_pkcs7 = 0
    pad16_count = 0
    len64_unpadded = 0
    oracle_hits = []
    split_hits = []

    for label, pw_str in pws:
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
                        oracle_hits.append((label, vname, tname, md, res))
                        print(f"[ORACLE HIT] {label} ({vname}, {tname}, {md}) -> {res['tipo']} | { {k:v for k,v in res.items() if k!='pt'} } | pt[:48]={res['pt'][:48]!r}")

                    # Conteo exacto de PKCS#7, pad==16 y Split-Key en unpadded de 64 bytes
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
                            k_sum = ((k1 + k2) % go.SECP_N).to_bytes(32, 'big')
                            k_xor = (k1 ^ k2).to_bytes(32, 'big')
                            for sk_name, sk_bytes in (('k1+k2', k_sum), ('k1^k2', k_xor)):
                                ok, w = go.check_secp256k1_privkey(sk_bytes)
                                if ok:
                                    split_hits.append((label, vname, tname, md, sk_name, w))
                                    print(f"[SPLIT-KEY HIT!] {label} ({vname}, {tname}, {md}) {sk_name} -> {w}")

    dt = time.time() - t0
    print("\n=== RESUMEN RE-AUDITORIA CON gsmg_oracle.py ===")
    print(f"Operaciones AES totales: {total_ops}")
    print(f"Padding PKCS#7 válido:   {valid_pkcs7} (esperado aleatorio ~{total_ops/256:.1f})")
    print(f"Padding == 16 (0x10x16): {pad16_count}")
    print(f"Unpadded == 64 bytes:    {len64_unpadded}")
    print(f"Hits gsmg_oracle.py:     {len(oracle_hits)}")
    print(f"Hits Split-Key 64B:      {len(split_hits)}")
    print(f"Tiempo:                  {dt:.2f}s")


if __name__ == '__main__':
    main()
