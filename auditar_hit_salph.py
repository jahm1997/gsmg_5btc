import hashlib, base64
from Crypto.Cipher import AES

# Reproducir exactamente el descifrado
ct_full = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")[16:]
salt = base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")[8:16]

# Candidate: sha_upper de "the flower blossoms through what seems to be a concrete surface"
s = "the flower blossoms through what seems to be a concrete surface"
h_upper = hashlib.sha256(s.encode()).hexdigest().upper().encode()

def evp(pw: bytes, salt: bytes, md="sha256"):
    out = b""; d_i = b""
    while len(out) < 48:
        d_i = hashlib.new(md, d_i + pw + salt).digest()
        out += d_i
    return out[:32], out[32:48]

k, iv = evp(h_upper, salt, "sha256")
pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct_full)
pad = pt[-1]
clean = pt[:-pad]

print(f"Longitud clean: {len(clean)} bytes")
print(f"Padding byte: {pad} (0x{pad:02x})")
print(f"Hex dump completo:\n{clean.hex()}\n")

# Analizar propiedades criptográficas
printable = [b for b in clean if 32 <= b < 127]
print(f"Caracteres imprimibles: {len(printable)} / {len(clean)} ({len(printable)/len(clean)*100:.1f}%)")

# Entropía de Shannon
import math
from collections import Counter
counts = Counter(clean)
entropy = -sum((c/len(clean)) * math.log2(c/len(clean)) for c in counts.values())
print(f"Entropia de Shannon: {entropy:.4f} bits/byte (aleatorio puro ~ 8.0, texto ingles ~ 4.5)")

# Indice de Coincidencia (IC)
N = len(clean)
ic = sum(f * (f - 1) for f in counts.values()) / (N * (N - 1))
print(f"Indice de Coincidencia (IC): {ic:.4f} (aleatorio ~ 0.038, ingles ~ 0.067)")

# Test Beaufort con THEMATRIXHASYOU
def beaufort_dec(data, key):
    res = []
    key_bytes = key.encode('latin1')
    for i, b in enumerate(data):
        k_b = key_bytes[i % len(key_bytes)]
        res.append((k_b - b) % 256)
    return bytes(res)

pt_beaufort = beaufort_dec(clean, "THEMATRIXHASYOU")
ic_beaufort = sum(f * (f - 1) for f in Counter(pt_beaufort).values()) / (N * (N - 1))
print(f"Beaufort con THEMATRIXHASYOU -> IC: {ic_beaufort:.4f}")

# Test H8 involution
def h8_trans(data):
    # En H8, b' = 255 - b o b' = (b ^ 0xff)
    return bytes(b ^ 0xff for b in data)

pt_h8 = h8_trans(clean)
print(f"H8 transform -> Printable: {sum(1 for b in pt_h8 if 32 <= b < 127)/len(pt_h8)*100:.1f}%")

