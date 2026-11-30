dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
base_map = {'o': '0'}
for i in range(1, 10):
    base_map[chr(ord('a') + i - 1)] = str(i)
dbbi_digs = "".join(base_map[c] for c in dbbi)
print(f"dbbi as decimal digits (len {len(dbbi_digs)}):\n{dbbi_digs}\n")

candidates = [
    "follow the white rabbit down the hole",
    "follow the white rabbit into the nest",
    "follow the white rabbit to the burrow",
    "reinserting the prime basics right now",
    "the feeling of salvation is within you",
    "there is another door to be discovered",
    "our first hint is your last command ok",
    "roses are white but often red yellow..",
    "the flower blossoms through concrete..",
    "in case you manage to crack this puzzle",
    "yellow blue primes matrix sum list now",
    "yellowblueprimes matrixsumlist yinyang",
    "yellowblueprimes and matrixsumlist now",
    "matrixsumlist yellowblueprimes yinyang",
    "the seed is planted in the deep ground",
    "salvation is the feeling of this phase"
]

print("Comparando frases candidatas de 37-38 caracteres con dbbi_digs:")
print("=" * 75)

for text in candidates:
    b = text.encode('ascii')
    h = b.hex()
    n = int(h, 16)
    s = str(n)
    
    # Check length
    match_count = 0
    diffs = []
    min_len = min(len(s), len(dbbi_digs))
    for i in range(min_len):
        if s[i] == dbbi_digs[i]:
            match_count += 1
        elif s[i] == '0':
            # This is where candidate has a 0!
            diffs.append((i, dbbi_digs[i], '0'))
            
    print(f"Texto: '{text}' (len {len(text)} | dec_len {len(s)})")
    print(f"  Coincidencias exactas: {match_count}/{min_len}")
    if match_count > 15:
        print(f"  🌟 ALTA COINCIDENCIA: {match_count} dígitos coinciden!")

