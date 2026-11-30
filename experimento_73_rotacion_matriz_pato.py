from PIL import Image

# 1. Load 14x14 matrix from puzzle.png
img = Image.open("puzzles/gsmg_5btc/gsmg_repo/puzzle.png").convert("RGB")
cell_w = 1047 / 14
cell_h = 1047 / 14

matrix = []
for r in range(14):
    row = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        col = img.getpixel((cx, cy))
        # Rule of Phase 0:
        # Black (0,0,0) or Blue (63,72,204) = 1
        # Yellow (255,242,0) or White (255,255,255) = 0
        if (col[0] < 50 and col[1] < 50 and col[2] < 50) or (col[0] < 100 and col[1] < 100 and col[2] > 150):
            bit = 1
        else:
            bit = 0
        row.append(bit)
    matrix.append(row)

# Rotate matrix functions
def rot90_cw(m):
    # 90 degrees clockwise: right becomes bottom
    return [list(reversed(col)) for col in zip(*m)]

def rot180(m):
    return [list(reversed(row)) for row in reversed(m)]

def rot270_cw(m):
    # 90 degrees counterclockwise
    return [list(col) for col in reversed(list(zip(*m)))]

# CCW Spiral coordinates (down, right, up, left)
def spiral_ccw(N=14):
    coords = []
    top, bottom, left, right = 0, N - 1, 0, N - 1
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): coords.append((r, left))
        left += 1
        for c in range(left, right + 1): coords.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): coords.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): coords.append((top, c))
            top += 1
    return coords

# CW Spiral coordinates (right, down, left, up)
def spiral_cw(N=14):
    coords = []
    top, bottom, left, right = 0, N - 1, 0, N - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1): coords.append((top, c))
        top += 1
        for r in range(top, bottom + 1): coords.append((r, right))
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): coords.append((bottom, c))
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): coords.append((r, left))
            left += 1
    return coords

rotations = {
    "original_0deg": matrix,
    "rot_90deg_cw": rot90_cw(matrix),
    "rot_180deg": rot180(matrix),
    "rot_270deg_cw": rot270_cw(matrix),
}

paths = {
    "spiral_ccw": spiral_ccw(14),
    "spiral_cw": spiral_cw(14),
}

print("=== VERIFICACIÓN DE LECTURA POR ROTACIÓN ===")

for rname, rmat in rotations.items():
    for pname, path in paths.items():
        bits = [rmat[r][c] for r, c in path]
        bstr = "".join(str(b) for b in bits)
        
        # Convert to 8-bit ASCII characters (24 full bytes = 192 bits)
        # Try offset 0 to 7
        for off in range(8):
            chunk = bstr[off:off+192]
            if len(chunk) == 192:
                b_bytes = bytes(int(chunk[i:i+8], 2) for i in range(0, 192, 8))
                pr = sum(1 for x in b_bytes if 32 <= x <= 126 or x in (9,10,13)) / len(b_bytes)
                ascii_text = "".join(chr(x) if 32 <= x <= 126 else "." for x in b_bytes)
                if pr > 0.4:
                    print(f"\n[!] Coincidencia de texto: {rname} + {pname} (offset {off}, pr={pr:.2f})")
                    print(f"    Texto: {ascii_text}")
                    print(f"    Hex  : {b_bytes.hex()}")

# Now test any resulting text strings as OpenSSL passwords
import base64
import hashlib
from Crypto.Cipher import AES

def evp(passphrase_bytes, salt, md='md5'):
    key_iv = b''
    prev = b''
    while len(key_iv) < 48:
        prev = hashlib.new(md, prev + passphrase_bytes + salt).digest()
        key_iv += prev
    return key_iv[:32], key_iv[32:48]

def decrypt_openssl(raw_ct, passphrase, md='md5'):
    if len(raw_ct) < 16 or raw_ct[:8] != b'Salted__': return None
    salt = raw_ct[8:16]; ct = raw_ct[16:]
    passphrase_bytes = passphrase.encode('utf-8') if isinstance(passphrase, str) else passphrase
    key, iv = evp(passphrase_bytes, salt, md)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        return pt[:-pad]
    return None

targets = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt")
]:
    with open(f"puzzles/gsmg_5btc/{fname}", "r") as f:
        targets[name] = base64.b64decode(f.read().strip())

# Test extracted texts as passwords
tested = 0
hits = 0
for rname, rmat in rotations.items():
    for pname, path in paths.items():
        bits = [rmat[r][c] for r, c in path]
        bstr = "".join(str(b) for b in bits)
        for off in range(8):
            chunk = bstr[off:off+192]
            if len(chunk) == 192:
                b_bytes = bytes(int(chunk[i:i+8], 2) for i in range(0, 192, 8))
                cand_str = b_bytes.decode('ascii', errors='ignore').strip()
                if cand_str:
                    for cand in [cand_str, b_bytes.hex()]:
                        tested += 1
                        for md in ['md5', 'sha256']:
                            for tname, raw_ct in targets.items():
                                res = decrypt_openssl(raw_ct, cand, md=md)
                                if res is not None and len(res) > 0:
                                    pr = sum(1 for x in res if 32 <= x <= 126 or x in (9,10,13)) / len(res)
                                    if pr > 0.6:
                                        print(f"\n[★★★ HIT ABIERTO ★★★] Target: {tname} | Password: {cand}")
                                        print(f"Plaintext: {res}")
                                        hits += 1

print(f"\nTotal combinaciones probadas: {tested} | Aciertos: {hits}")

