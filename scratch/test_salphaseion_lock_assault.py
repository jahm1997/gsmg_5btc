import sys
import hashlib
import base64
import itertools
from pathlib import Path

BASE_DIR = Path("puzzles/gsmg_5btc")
sys.path.insert(0, str(BASE_DIR))
import gsmg_oracle

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salph = base64.b64decode(b"".join(f.read().split()))
print(f"Loaded ct_salphaseion.txt: {len(ct_salph)} bytes")

# Core components
first_hints = [
    "479484", "479 484", "479,484", "479", "484",
    "theseedisplanted", "the seed is planted",
    "rosesarewhitebutoftenred", "roses are white but often red",
    "yellowhasanumberandsodoesblue", "yellow has a number and so does blue",
    "causality", "everythingconnectstoeverythingelse",
    "theflowerblossomsthroughconcrete",
    "first", "zero", "1", "0"
]

last_commands = [
    "enter", "thispassword", "ciaobellao", "quit", "exit",
    "pointtoyin", "point to yin", "poitoyin", "yinyang", "yin",
    "whiterabbit", "followthewhiterabbit", "rabbit",
    "salvation", "salphation", "salphaseion",
    "evensoviet", "soviet", "math", "red", "redd"
]

candidates = set()

# 1. Direct hints and commands
for h in first_hints + last_commands:
    candidates.add(h)
    candidates.add(h.upper())

# 2. Combinations: first hint + last command
for h in first_hints:
    for cmd in last_commands:
        for sep in ["", " ", ":", "_"]:
            candidates.add(f"{h}{sep}{cmd}")
            candidates.add(f"{cmd}{sep}{h}")

# 3. Terminal pipeline: shabef(first hint) + enter + shabef(last command)
for h in first_hints[:8]:
    for cmd in last_commands[:8]:
        h_sha = hashlib.sha256(h.encode()).hexdigest()
        cmd_sha = hashlib.sha256(cmd.encode()).hexdigest()
        candidates.add(h_sha)
        candidates.add(cmd_sha)
        candidates.add(f"{h_sha}enter{cmd_sha}")
        candidates.add(f"{h_sha} enter {cmd_sha}")
        candidates.add(f"{h_sha}{cmd_sha}")

# 4. Hashes of all candidates
hash_candidates = set()
for c in list(candidates):
    c_bytes = c.encode()
    hash_candidates.add(hashlib.sha256(c_bytes).hexdigest())
    hash_candidates.add(hashlib.sha256(c_bytes).digest())
    hash_candidates.add(hashlib.md5(c_bytes).hexdigest())

all_passphrases = list(candidates) + list(hash_candidates)
print(f"Total unique passphrases to evaluate on ct_salphaseion.txt: {len(all_passphrases)}")

hits = []
for idx, pw in enumerate(all_passphrases):
    if isinstance(pw, str):
        pw_bytes = pw.encode("utf-8")
    else:
        pw_bytes = pw
        
    for md_alg in ["sha256", "md5"]:
        res = gsmg_oracle.evaluar_candidato_aes(ct_salph, pw_bytes, md=md_alg)
        if res and res.get("valid_pad"):
            hits.append((pw, md_alg, res))
            print(f"!!! HIT FOUND !!! pw={pw} md={md_alg} racha={res['racha']}")
            print("PT:", repr(res["pt_unpadded"][:64]))

print(f"Evaluation complete. Valid PKCS#7 hits: {len(hits)}")
