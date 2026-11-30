import sys, hashlib, base64
from pathlib import Path

sys.path.insert(0, ".")
import gsmg_oracle

cand_str = "drsguofsnylbqswdhaqyhzcbfjrdjjnodqmfnbvxedjrkfrsctvhwwoobgcbtcas"
assert len(cand_str) == 64

# Targets
targets = {}
for fname in ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt"]:
    p = Path(fname)
    if p.exists():
        raw = p.read_bytes()
        ct = base64.b64decode(b"".join(raw.split()))
        targets[fname] = ct

print("=== EVALUACIÓN EN ORÁCULOS DE drsguof... ===")
cands_to_test = [
    cand_str,
    cand_str.upper(),
    cand_str[::-1],
    cand_str.replace("jrk", "JRK"),
    cand_str.replace("btc", "BTC"),
    # Substring from jrk onwards
    cand_str[42:],
    cand_str[:42],
]

for c in cands_to_test:
    b = c.encode('ascii')
    h = hashlib.sha256(b).hexdigest().encode('ascii')
    
    # Test secp256k1
    if len(b) >= 32:
        for off in range(len(b) - 31):
            w = b[off:off+32]
            ok, wallet = gsmg_oracle.check_secp256k1_privkey(w)
            if ok:
                print(f"!!! SECP256K1 DIRECT HIT !!! Wallet: {wallet}, Key: {w.hex()}")
    
    # Test AES oracles
    for pw in [b, h]:
        for md in ['sha256', 'md5']:
            for t_name, ct in targets.items():
                res = gsmg_oracle.evaluar_candidato_aes(ct, pw, md=md)
                if res and (res.get('racha', 0) >= 16 or res.get('tipo') == 'SECP256K1_HIT'):
                    print(f"!!! HIT EN {t_name} con {c[:30]} (md={md}) -> {res}")

print("Evaluación de oráculos completada.")
