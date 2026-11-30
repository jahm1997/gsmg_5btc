words = [
    "yellowblueprimes",
    "yellow blue primes",
    "yellowblue",
    "primes",
    "yinyang",
    "yin yang",
    "salvation",
    "the feeling of salvation",
    "follow the white rabbit",
    "our first hint is your last command",
    "theseedisplanted"
]

print("Cálculo de Entero Decimal y Dígitos para cada Frase Objetivo:")
print("=" * 70)
for w in words:
    b = w.encode('ascii')
    h = b.hex()
    n = int(h, 16)
    s = str(n)
    print(f"Palabra: '{w}' ({len(w)} chars)")
    print(f"  Hex:     {h}")
    print(f"  Decimal: {s}")
    print(f"  Dígitos: {len(s)} dígitos decimales\n")

