import base64

with open('puzzles/gsmg_5btc/ct_cosmic.txt', 'rb') as f:
    data = f.read().strip()

print("ct_cosmic raw len:", len(data))
print("ct_cosmic first 50 bytes:", data[:50])

d = base64.b64decode(data) if not data.startswith(b'Salted__') else data
print("ct_cosmic decoded len:", len(d))
print("magic:", d[:8])
print("salt:", d[8:16].hex())
print("ciphertext len:", len(d[16:]))
print("ciphertext blocks:", len(d[16:]) / 16)

