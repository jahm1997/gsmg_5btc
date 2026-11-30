import hashlib, base64
from Crypto.Cipher import AES

def load_oracle(fn):
    raw = open(f"puzzles/gsmg_5btc/{fn}", "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

# Load full salph_inner (80 B CT)
salt_salph, ct_salph = load_oracle("ct_salphaseion.txt")

# Load Line 1 of salph_inner alone (32 B CT, salt: 3ab585348552415d)
b64_line1 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
raw_line1 = base64.b64decode(b64_line1)
salt_line1 = raw_line1[8:16]
ct_line1 = raw_line1[16:]

# Load cosmic oracle
salt_cosmic, ct_cosmic = load_oracle("ct_cosmic.txt")

def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

def test_on_all(pw_bytes, desc=""):
    # Test on full salph_inner
    for md in ("md5", "sha256"):
        k, iv = evp(pw_bytes, salt_salph, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_salph)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
            ratio = printable / max(1, len(clean))
            if ratio >= 0.70 or b"salvation" in clean.lower() or b"yinyang" in clean.lower():
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN salph_inner ({md})!!! 🎉🎉🎉")
                print(f"Desc: {desc} | Key: {pw_bytes[:60]}")
                print(f"PT ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                return True

    # Test on Line 1 alone (32 bytes CT)
    for md in ("md5", "sha256"):
        k, iv = evp(pw_bytes, salt_line1, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_line1)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
            ratio = printable / max(1, len(clean))
            if ratio >= 0.70:
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN Line 1 alone ({md})!!! 🎉🎉🎉")
                print(f"Desc: {desc} | Key: {pw_bytes[:60]}")
                print(f"PT ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                return True

    # Test on cosmic
    for md in ("md5", "sha256"):
        k, iv = evp(pw_bytes, salt_cosmic, md)
        pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_cosmic)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13))
            ratio = printable / max(1, len(clean))
            if ratio >= 0.70 or (clean.startswith(b"5") and len(clean) >= 51) or (clean.startswith(b"K") and len(clean) >= 51) or (clean.startswith(b"L") and len(clean) >= 51):
                print(f"\n🎉🎉🎉 ¡¡¡HIT CONFIRMADO EN cosmic ({md})!!! 🎉🎉🎉")
                print(f"Desc: {desc} | Key: {pw_bytes[:60]}")
                print(f"PT ({len(clean)}B, ratio={ratio:.2f}): {clean[:120]}")
                return True
    return False

# Commands
first_hints = [
    # Phase 0 genesis instruction:
    'GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe',
    'echo -n "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe" | sha256sum',
    'echo -n GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe | sha256sum',
    'sha256(GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe)',
    'openssl sha256',
    'sha256sum',
    '!!',
    'theseedisplanted',
    'the seed is planted',
    'gsmg.io/theseedisplanted',
    'https://gsmg.io/theseedisplanted',
    # Telegram #225 first hint:
    'theflowerblossomsthroughwhatseemstobeaconcretesurface',
    'the flower blossoms through what seems to be a concrete surface',
    # Pointers:
    'thispassword',
    'ourfirsthintisyourlastcommand',
    'our first hint is your last command',
]

# Answers
answers = [
    '89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32',
    '89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32  -',
    '(stdin)= 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32',
    '5ac40783f98c8c7f078a6d4b584eb2f208c2a9a8be177b9666cf403cfb069d2a',
    'theseedisplanted',
    'salphaseion',
    'thispassword',
    'matrixsumlist',
    'lastwordsbeforearchichoice',
    'yinyang',
    'salvation',
    '200 OK',
    '302 Found',
]

candidates = set()

for cmd in first_hints:
    h_cmd_hex = hashlib.sha256(cmd.encode()).hexdigest()
    h_cmd_raw = hashlib.sha256(cmd.encode()).digest()
    
    # Solo command
    candidates.add((cmd.encode(), f"cmd: {cmd[:25]}"))
    candidates.add((h_cmd_hex.encode(), f"sha256(cmd): {cmd[:25]}"))
    candidates.add((h_cmd_raw, f"sha256_raw(cmd): {cmd[:25]}"))

    for ans in answers:
        h_ans_hex = hashlib.sha256(ans.encode()).hexdigest()
        h_ans_raw = hashlib.sha256(ans.encode()).digest()

        # Solo answer
        candidates.add((ans.encode(), f"ans: {ans[:25]}"))
        candidates.add((h_ans_hex.encode(), f"sha256(ans): {ans[:25]}"))

        # Combinaciones interactivas
        # A: sha256(cmd) + sha256(ans)
        candidates.add(((h_cmd_hex + h_ans_hex).encode(), f"h(cmd)+h(ans)"))
        candidates.add(((h_cmd_hex + "\n" + h_ans_hex).encode(), f"h(cmd)+\\n+h(ans)"))
        candidates.add(((h_cmd_hex + " " + h_ans_hex).encode(), f"h(cmd)+space+h(ans)"))
        candidates.add(((h_cmd_hex + "enter" + h_ans_hex).encode(), f"h(cmd)+enter+h(ans)"))

        # B: cmd + enter + ans
        candidates.add(((cmd + ans).encode(), f"cmd+ans"))
        candidates.add(((cmd + "\n" + ans).encode(), f"cmd+\\n+ans"))
        candidates.add(((cmd + " " + ans).encode(), f"cmd+space+ans"))
        candidates.add(((cmd + "enter" + ans).encode(), f"cmd+enter+ans"))

        # C: sha256 sobre la sesión completa
        candidates.add((hashlib.sha256((cmd + "\n" + ans).encode()).hexdigest().encode(), f"sha(cmd+\\n+ans)"))
        candidates.add((hashlib.sha256((h_cmd_hex + h_ans_hex).encode()).hexdigest().encode(), f"sha(h_cmd+h_ans)"))
        candidates.add((hashlib.sha256((h_cmd_hex + "\n" + h_ans_hex).encode()).hexdigest().encode(), f"sha(h_cmd+\\n+h_ans)"))

        # D: XOR byte a byte de los dos hashes de 32 bytes
        xor_32 = bytes(a ^ b for a, b in zip(h_cmd_raw, h_ans_raw))
        candidates.add((xor_32, f"xor(h_cmd, h_ans)"))
        candidates.add((xor_32.hex().encode(), f"xor_hex(h_cmd, h_ans)"))
        candidates.add((hashlib.sha256(xor_32).hexdigest().encode(), f"sha(xor(h_cmd, h_ans))"))

print(f"Total candidates in Opción 1: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_on_all(cand, desc):
        hits += 1
        break

print(f"Opción 1 terminada. Total evaluados: {len(candidates)}, Hits: {hits}")

