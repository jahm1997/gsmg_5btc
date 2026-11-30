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


def build_hrojo_candidates():
    poem_lines = [
        "Roses are White but often Red.",
        "Roses are White but often Red",
        "roses are white but often red",
        "rosesarewhitebutoftenred",
        "Yellow has a number and so does Blue.",
        "Yellow has a number and so does Blue",
        "yellow has a number and so does blue",
        "yellowhasanumberandsodoesblue",
        "Go back to the first puzzle piece without further ado.",
        "Go back to the first puzzle piece without further ado",
        "go back to the first puzzle piece without further ado",
        "gobacktothefirstpuzzlepiecewithoutfurtherado",
        "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
        "it might have shown you only one door beware that the rabbits nest may contain a whole lot more",
        "rabbits nest", "rabbitsnest", "Hush hush.", "hushhush",
        "Roses are White but often Red.\nYellow has a number and so does Blue.\nGo back to the first puzzle piece without further ado.\n\nIt might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
        "Roses are White but often Red. Yellow has a number and so does Blue. Go back to the first puzzle piece without further ado. It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    ]
    nums = [
        "9246", "9 2 4 6", "46", "713", "7 13", "91",
        "95", "15", "101", "479", "484", "479484", "479_484",
        "9515479484", "10115479484", "RRRRBBBN", "431", "4R3B1K",
        "924671391", "2469", "4692",
    ]
    cands = set()
    for s in poem_lines + nums:
        cands.add(s)
        cands.add(hashlib.sha256(s.encode()).hexdigest())
        cands.add(hashlib.sha512(s.encode()).hexdigest())
    for p in poem_lines[:8]:
        for n in nums[:10]:
            for comb in (f"{p}{n}", f"{n}{p}", f"{p} {n}"):
                cands.add(comb)
                cands.add(hashlib.sha256(comb.encode()).hexdigest())
    return sorted(cands)


def main():
    t0 = time.time()
    cands = build_hrojo_candidates()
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
    print(f"=== RUTA #2 (hrojo / #1710 poema) REVALIDADA CON gsmg_oracle.py ===")
    print(f"Llaves únicas: {len(cands)} | Ops AES: {ops} | PKCS#7 válidos: {valid_pad} (~{ops/256:.1f}) | Hits: {len(hits)} | Tiempo: {time.time()-t0:.2f}s")


if __name__ == '__main__':
    main()
