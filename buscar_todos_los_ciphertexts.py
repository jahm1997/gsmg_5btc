import os, base64

base_dir = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

ciphertexts = []
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith(('.txt', '.bin', '.hex', '.b64', '.json', '.js', '.md')):
            p = os.path.join(root, f)
            try:
                with open(p, 'rb') as fp:
                    content = fp.read()
                    # Check for Salted__ raw
                    idx = 0
                    while True:
                        idx = content.find(b"Salted__", idx)
                        if idx == -1: break
                        salt = content[idx+8:idx+16]
                        ct = content[idx+16:idx+16+100]
                        ciphertexts.append((f, 'raw', idx, salt.hex(), len(content)-idx))
                        idx += 8
                    # Check for U2FsdGVkX1 (Base64 of Salted__)
                    idx = 0
                    while True:
                        idx = content.find(b"U2FsdGVkX1", idx)
                        if idx == -1: break
                        b64_sample = content[idx:idx+120].decode('ascii', errors='ignore')
                        ciphertexts.append((f, 'b64', idx, b64_sample[:30], len(b64_sample)))
                        idx += 10
            except Exception:
                pass

print(f"Total OpenSSL ciphertexts found in workspace: {len(ciphertexts)}")
for c in set(ciphertexts):
    print(c)

