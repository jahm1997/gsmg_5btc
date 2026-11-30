import base58

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

print(f"{'Pos':<4} {'Addr1':<6} {'Addr2':<6} {'Match':<6} {'Diff(ASCII)':<12} {'Diff(Alpha)':<12} {'Base58(1)':<10} {'Base58(2)':<10}")
print("-" * 75)

b58_alpha = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

for i in range(len(addr1)):
    c1 = addr1[i]
    c2 = addr2[i]
    m = "==" if c1 == c2 else "!="
    d_ascii = ord(c1) - ord(c2)
    
    # Alphabet diff if both alpha
    if c1.isalpha() and c2.isalpha():
        d_alpha = (ord(c1.lower()) - ord(c2.lower()))
    else:
        d_alpha = "-"
        
    idx1 = b58_alpha.index(c1)
    idx2 = b58_alpha.index(c2)
    
    print(f"{i:<4} {c1:<6} {c2:<6} {m:<6} {d_ascii:<12} {str(d_alpha):<12} {idx1:<10} {idx2:<10}")

print("\n--- RESUMEN ---")
matches = [i for i in range(len(addr1)) if addr1[i] == addr2[i]]
print(f"Posiciones idénticas: {matches}")
for i in matches:
    print(f"  Pos {i}: '{addr1[i]}'")

# Unique characters
set1 = set(addr1)
set2 = set(addr2)
print(f"\nCaracteres solo en Addr1: {''.join(sorted(set1 - set2))}")
print(f"Caracteres solo en Addr2: {''.join(sorted(set2 - set1))}")
print(f"Caracteres compartidos: {''.join(sorted(set1 & set2))}")

