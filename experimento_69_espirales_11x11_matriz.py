import base64
import hashlib
from Crypto.Cipher import AES

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# 1. Reconstruct dbbi + faed
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

total_str = dbbi + faed
prime_chars = [total_str[p - 1] for p in range(1, 662) if is_prime(p)]
assert len(prime_chars) == 121

# Create 11x11 grid
grid = [prime_chars[i*11:(i+1)*11] for i in range(11)]

# Spiral generation functions for an NxN grid
def spiral_ccw_topleft(N):
    # Phase 0 style: start (0,0), go Down, Right, Up, Left...
    coords = []
    top, bottom, left, right = 0, N - 1, 0, N - 1
    while top <= bottom and left <= right:
        # Down
        for r in range(top, bottom + 1):
            coords.append((r, left))
        left += 1
        # Right
        for c in range(left, right + 1):
            coords.append((bottom, c))
        bottom -= 1
        # Up
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, right))
            right -= 1
        # Left
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((top, c))
            top += 1
    return coords

def spiral_cw_topleft(N):
    # Clockwise: start (0,0), go Right, Down, Left, Up...
    coords = []
    top, bottom, left, right = 0, N - 1, 0, N - 1
    while top <= bottom and left <= right:
        # Right
        for c in range(left, right + 1):
            coords.append((top, c))
        top += 1
        # Down
        for r in range(top, bottom + 1):
            coords.append((r, right))
        right -= 1
        # Left
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((bottom, c))
            bottom -= 1
        # Up
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, left))
            left += 1
    return coords

def spiral_from_center(N, ccw=True):
    # From center (5,5) outward
    coords = [(N//2, N//2)]
    r, c = N//2, N//2
    step = 1
    # directions: if ccw: left, down, right, up
    # if cw: right, down, left, up
    dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)] if ccw else [(0, 1), (1, 0), (0, -1), (-1, 0)]
    d_idx = 0
    while len(coords) < N * N:
        for _ in range(2):
            dr, dc = dirs[d_idx]
            for _ in range(step):
                r += dr
                c += dc
                if 0 <= r < N and 0 <= c < N:
                    coords.append((r, c))
            d_idx = (d_idx + 1) % 4
        step += 1
    return coords[:N*N]

traversals = {
    "spiral_ccw_phase0": spiral_ccw_topleft(11),
    "spiral_cw": spiral_cw_topleft(11),
    "spiral_center_ccw": spiral_from_center(11, ccw=True),
    "spiral_center_cw": spiral_from_center(11, ccw=False),
}

# Inverted spirals (reading from inner to outer or vice-versa)
traversals["spiral_ccw_phase0_rev"] = list(reversed(traversals["spiral_ccw_phase0"]))
traversals["spiral_cw_rev"] = list(reversed(traversals["spiral_cw"]))

# Binary filter definitions
filters = {
    "par_1_impar_0": lambda c: 1 if (ord(c) - 96) % 2 == 0 else 0,
    "impar_1_par_0": lambda c: 1 if (ord(c) - 96) % 2 != 0 else 0,
    "vocal_1_cons_0": lambda c: 1 if c in "aei" else 0,
    "cons_1_vocal_0": lambda c: 1 if c not in "aei" else 0,
    "primo_1_comp_0": lambda c: 1 if c in "bceg" else 0,
    "comp_1_primo_0": lambda c: 1 if c not in "bceg" else 0,
    "alto_1_bajo_0": lambda c: 1 if ord(c) - 96 > 5 else 0,
    "bajo_1_alto_0": lambda c: 1 if ord(c) - 96 <= 5 else 0,
}

print(f"Total traversals: {len(traversals)}")
print(f"Total filters: {len(filters)}")

# Generate candidates
candidates = set()

# 1. Raw characters in spiral orders
for tname, path in traversals.items():
    s_chars = "".join(grid[r][c] for r, c in path)
    candidates.add(s_chars)
    candidates.add(s_chars[:91]) # dbbi length
    candidates.add(s_chars[:34]) # Bitcoin address length

# 2. Binary bits in spiral orders converted to ASCII bytes
for tname, path in traversals.items():
    for fname, ffunc in filters.items():
        bits = [ffunc(grid[r][c]) for r, c in path]
        bstr = "".join(str(b) for b in bits)
        candidates.add(bstr)
        
        # Bits to 8-bit ASCII characters (bits 0..120)
        bytes_15_a = bytes(int(bstr[i:i+8], 2) for i in range(0, 120, 8))
        # (bits 1..121)
        bytes_15_b = bytes(int(bstr[i:i+8], 2) for i in range(1, 121, 8))
        
        candidates.add(bytes_15_a.hex())
        candidates.add(bytes_15_b.hex())
        
        # Check printable ASCII
        for b_cand, off in [(bytes_15_a, 0), (bytes_15_b, 1)]:
            pr = sum(1 for x in b_cand if 32 <= x <= 126 or x in (9,10,13)) / len(b_cand)
            if pr > 0.6:
                ascii_str = "".join(chr(x) if 32 <= x <= 126 else "." for x in b_cand)
                print(f"[!] Printable match! {tname} + {fname} (offset {off}, pr={pr:.2f}): {ascii_str}")
                candidates.add(b_cand.decode('ascii', errors='ignore'))

# OpenSSL decryption test setup
def evp(passphrase_bytes, salt, md='md5'):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.new(md, prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(raw_ct, passphrase, md='md5'):
    if len(raw_ct) < 16 or raw_ct[:8] != b'Salted__':
        return None
    salt = raw_ct[8:16]
    ct = raw_ct[16:]
    if isinstance(passphrase, str):
        passphrase_bytes = passphrase.encode('utf-8')
    else:
        passphrase_bytes = passphrase
    key, iv = evp(passphrase_bytes, salt, md)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt[-pad:] == bytes([pad]) * pad:
            return pt[:-pad]
    return None

def printable_ratio(b):
    if not b:
        return 0.0
    return sum(1 for c in b if 32 <= c <= 126 or c in (9, 10, 13)) / len(b)

targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

print(f"\nTotal candidate passphrases generated: {len(candidates)}")

hits = 0
for cand in list(candidates):
    b = cand.encode('utf-8')
    variations = [
        cand,
        hashlib.sha256(b).hexdigest(),
        hashlib.sha256(hashlib.sha256(b).digest()).hexdigest()
    ]
    for v in variations:
        for md in ['md5', 'sha256']:
            for tname, raw_ct in targets.items():
                res = decrypt_openssl(raw_ct, v, md=md)
                if res is not None:
                    pr = printable_ratio(res)
                    if pr > 0.6:
                        print(f"\n[★★★ ¡CANDADO ABIERTO POR ESPIRAL! ★★★] Target: {tname} | KDF: {md}")
                        print(f"Password: {v}")
                        print(f"Plaintext ({len(res)}B): {res[:500]}")
                        hits += 1

print(f"Fin del experimento de espirales. Total aciertos: {hits}")

