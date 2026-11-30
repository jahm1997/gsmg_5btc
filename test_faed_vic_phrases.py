import json
import string

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

markers = ('g', 'i')
tokens = []
i = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        i += 1
    else:
        tokens.append(faed[i:i+2])
        i += 2

row0_tokens = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_tokens = ['ga', 'gb', 'gc', 'gd', 'ge', 'gf', 'gg', 'gh', 'gi']
row2_tokens = ['ia', 'ib', 'ic', 'id', 'ie', 'if', 'ig', 'ih', 'ii']

ALPHABET_25 = "ABCDEFGHIKLMNOPQRSTUVWXYZ"

phrases = [
    "FOLLOW THE WHITE RABBIT",
    "WHITE RABBIT",
    "THE SEED IS PLANTED",
    "ROSES ARE WHITE BUT OFTEN RED",
    "YELLOW HAS A NUMBER AND SO DOES BLUE",
    "BEWARE THAT THE RABBITS NEST IS DEEP AND DARK",
    "OUR FIRST HINT IS YOUR LAST COMMAND",
    "LAST WORDS BEFORE ARCHI CHOICE",
    "MATRIX SUM LIST",
    "YELLOW BLUE PRIMES",
    "SALVATION",
    "SALPHASEION",
    "YIN YANG",
    "COSMIC DUALITY",
    "REINSERTING THE PRIME BASICS",
    "WORTH HUNDRED FOURTY OF THE INVESTMENT",
    "RETURN TO THE SOURCE CODES",
    "THE FLOWER BLOSSOMS THROUGH CONCRETE",
    "CAUSALITY SAFENET LUNA HSM",
    "FUBCD KING ORACLE QUEEN THINGKY MVPS",
    "FUBCDORA LETHINGKY MVPS",
    "JRK BGRT SOWUT LUCY"
]

def make_board_from_phrase(phrase):
    clean = [c for c in phrase.upper().replace('J', 'I') if c in ALPHABET_25]
    seen = set()
    ordered = []
    for c in clean:
        if c not in seen:
            seen.add(c)
            ordered.append(c)
    # Append rest of alphabet
    for c in ALPHABET_25:
        if c not in seen:
            seen.add(c)
            ordered.append(c)
    assert len(ordered) == 25
    
    # Assign: 7 to row 0, 9 to row 1, 9 to row 2
    b = {}
    for tok, letter in zip(row0_tokens, ordered[:7]):
        b[tok] = letter
    for tok, letter in zip(row1_tokens, ordered[7:16]):
        b[tok] = letter
    for tok, letter in zip(row2_tokens, ordered[16:25]):
        b[tok] = letter
    return b

print(f"Probando {len(phrases)} tableros derivados de frases clave sobre faed (436 tokens)...")
print("=" * 75)

for p in phrases:
    b = make_board_from_phrase(p)
    pt = "".join([b[t] for t in tokens])
    
    # Score English words
    hits = []
    for target in ["THE", "AND", "YOU", "FOR", "THAT", "RABBIT", "MATRIX", "BIT", "HERE", "YIN", "YANG", "REVERSE"]:
        if target in pt:
            hits.append(target)
            
    if len(hits) >= 2 or "THE" in pt:
        print(f"Frase: '{p}' | Palabras: {hits}")
        print(f"  Inicio: {pt[:70]}")
        print(f"  Final:  {pt[-70:]}\n")

