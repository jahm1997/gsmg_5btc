import os
from PIL import Image

images = [
    "puzzles/gsmg_5btc/gsmg_repo/puzzle.png",
    "puzzles/gsmg_5btc/gsmg_repo/theseedisplanted.png",
    "puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png"
]

for img_path in images:
    if not os.path.exists(img_path):
        print(f"File not found: {img_path}")
        continue
    print(f"\n==========================================")
    print(f"FILE: {img_path}")
    print(f"Size: {os.path.getsize(img_path)} bytes")
    
    # 1. PIL metadata / info
    with Image.open(img_path) as im:
        print(f"Format: {im.format}, Size: {im.size}, Mode: {im.mode}")
        print(f"Info dict: {im.info}")
    
    # 2. Raw file inspection: PNG chunks or trailing data after IEND
    with open(img_path, "rb") as f:
        data = f.read()
    
    iend_pos = data.find(b"IEND")
    if iend_pos != -1:
        trailing = data[iend_pos + 8:] # 4 bytes IEND + 4 bytes CRC
        print(f"IEND position: {iend_pos}. Trailing bytes after IEND: {len(trailing)}")
        if len(trailing) > 0:
            print(f"Trailing hex: {trailing[:100].hex()}")
            print(f"Trailing ascii: {trailing[:100]}")
    else:
        print("No IEND chunk found (not a standard PNG?)")

    # 3. Search for interesting text strings in the raw file
    import re
    strings = re.findall(b"[A-Za-z0-9_\\-\\.\\/\\:]{5,}", data)
    print(f"Total ASCII strings (len >= 5): {len(strings)}")
    interesting = [s.decode('ascii', errors='ignore') for s in strings if any(k in s.lower() for k in [b"orwell", b"blair", b"room", b"101", b"double", b"doble", b"winston", b"julia", b"lucy", b"rabbit", b"salt", b"secret", b"pass", b"key"])]
    if interesting:
        print(f"Interesting strings: {interesting[:15]}")

