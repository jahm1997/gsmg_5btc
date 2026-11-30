import sys
sys.path.insert(0, ".")
import hashlib, base64
from pathlib import Path
import gsmg_oracle

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
pref_21 = "vozijbdtiqbrgveomznbc"
full_91 = pref_21 + "youwon" + tail_64

print(f"Tail 64 length: {len(tail_64)}")
print(f"Tail 64: {tail_64}")

# Check frequencies of tail 64
counts = {}
for c in tail_64:
    counts[c] = counts.get(c, 0) + 1
print("Counts in tail_64 (unique letters):", len(counts))

# Test tail_64 and variations as passphrase for ct_salphaseion and ct_cosmic
salph_raw = Path('ct_salphaseion.txt').read_bytes()
salph_ct = base64.b64decode(b"".join(salph_raw.split()))

cosmic_raw = Path('ct_cosmic.txt').read_bytes()
cosmic_ct = base64.b64decode(b"".join(cosmic_raw.split()))

cand_list = [
    tail_64,
    tail_64.upper(),
    pref_21,
    pref_21.upper(),
    full_91,
    full_91.upper(),
    "youwon",
    "YOUWON",
    "vic",
    "VIC",
    f"vic{tail_64}",
    f"youwon{tail_64}",
    f"{tail_64}youwon",
]

# Also sha256 of them
all_cands = set(cand_list)
for c in cand_list:
    h = hashlib.sha256(c.encode('utf-8')).hexdigest()
    all_cands.add(h)

print(f"Evaluating {len(all_cands)} candidates on salph_inner and cosmic...")
for cand in all_cands:
    pw = cand.encode('utf-8')
    for md in ['sha256', 'md5']:
        # test salph
        r_s = gsmg_oracle.evaluar_candidato_aes(salph_ct, pw, md=md)
        if r_s and (r_s.get('racha', 0) >= 16 or r_s.get('tipo') == 'SECP256K1_HIT'):
            print(f"HIT ON SALPH: {cand} (md={md}) -> {r_s}")
        # test cosmic
        r_c = gsmg_oracle.evaluar_candidato_aes(cosmic_ct, pw, md=md)
        if r_c and (r_c.get('racha', 0) >= 16 or r_c.get('tipo') == 'SECP256K1_HIT'):
            print(f"HIT ON COSMIC: {cand} (md={md}) -> {r_c}")

print("Evaluation complete.")
