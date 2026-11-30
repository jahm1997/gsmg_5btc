# Experimento 237: Descifrado de las partes de la salchicha usando 'youwon' como clave Vigenere / Beaufort

p1 = "vozijbdtiqbrgveomznbc"
p2 = "youwon"
p3 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

def vigenere_sub(ct, key):
    # pt = (ct - key) mod 26
    pt = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(c) - ord('a') - (ord(k) - ord('a'))) % 26
        pt.append(chr(ord('a') + v))
    return "".join(pt)

def vigenere_add(ct, key):
    # pt = (ct + key) mod 26
    pt = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(c) - ord('a') + (ord(k) - ord('a'))) % 26
        pt.append(chr(ord('a') + v))
    return "".join(pt)

def beaufort(ct, key):
    # pt = (key - ct) mod 26
    pt = []
    for i, c in enumerate(ct):
        k = key[i % len(key)]
        v = (ord(k) - ord('a') - (ord(c) - ord('a'))) % 26
        pt.append(chr(ord('a') + v))
    return "".join(pt)

keys = ["youwon", "vic", "vicyouwon", "thematrixhasyou", "sowut", "jrk", "jorkbogart", "lucy"]

print("=== DESCIFRADO DE P1 (head_21) ===")
for k in keys:
    print(f"Key: {k:<15} | V_sub: {vigenere_sub(p1, k)} | V_add: {vigenere_add(p1, k)} | Beaufort: {beaufort(p1, k)}")

print("\n=== DESCIFRADO DE middle_16 (de P1) ===")
mid16 = p1[4:20]
for k in keys:
    print(f"Key: {k:<15} | V_sub: {vigenere_sub(mid16, k)} | V_add: {vigenere_add(mid16, k)} | Beaufort: {beaufort(mid16, k)}")

print("\n=== DESCIFRADO DE P3 (tail_64) ===")
for k in keys:
    sub = vigenere_sub(p3, k)
    add = vigenere_add(p3, k)
    bft = beaufort(p3, k)
    print(f"Key: {k:<15} | V_sub: {sub[:30]}... | Beaufort: {bft[:30]}...")

