# experimento_405_beam_search_puente_completo.py
import sys
import urllib.request
import os

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

AZ = "abcdefghijklmnopqrstuvwxyz"

cands = []
for k in range(91):
    m_val = ord(M91[k].upper()) - ord('A')
    d_val = ord(dbbi[k].lower()) - ord('a')
    base_val = (d_val - m_val) % 26
    cands.append([AZ[(base_val + shift) % 26] for shift in [0, 9, 18]])

# Diccionario amplio de palabras en ingles comunes (3 a 10 letras)
# Descargar o usar palabras comunes de Unix / BIP39
word_set = set()
# Incluir BIP39
bip39_path = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\wordlist_bip39.txt"
if os.path.exists(bip39_path):
    with open(bip39_path, "r") as f:
        for w in f:
            word_set.add(w.strip().lower())

# Palabras cripto y vocabulario del puzzle
puzzle_words = [
    "you", "won", "guy", "to", "pass", "word", "the", "key", "keys", "door", "open", "exit", "quit",
    "desk", "terminal", "seed", "seeds", "quick", "fast", "hash", "find", "take", "make", "press",
    "enter", "type", "command", "choice", "yin", "yang", "half", "funds", "live", "wallet", "matrix",
    "source", "system", "zero", "one", "primes", "sum", "list", "blue", "yellow", "black", "white",
    "truth", "moment", "now", "here", "run", "step", "last", "first", "next", "back", "see", "eyes",
    "solve", "solved", "rabbit", "coney", "neo", "oracle", "architect", "game", "over", "play", "ready",
    "keep", "just", "case", "manage", "crack", "cipher", "think", "part", "both", "need", "also",
    "private", "public", "balance", "bitcoin", "satoshis", "block", "genesis", "address", "redeem",
    "secret", "master", "code", "plain", "text", "show", "give", "away", "promise", "view", "hand"
]
for w in puzzle_words:
    word_set.add(w.lower())

# Buscar recursivamente caminos que conecten palabras validas desde pos 21 hasta pos 90:
# Representamos el estado como: (pos, current_sentence, score)
# Usamos beam search
beam = [(21, [], 0)] # empezamos en pos 21 donde inicia 'you'
BEAM_WIDTH = 500

for step in range(30): # max 30 palabras
    new_beam = []
    for pos, words, score in beam:
        if pos >= 90:
            new_beam.append((pos, words, score))
            continue
            
        # Explorar palabras de longitud 2 a 10 que empiecen en 'pos'
        for l in range(2, 11):
            if pos + l <= 91:
                # Generar posibles palabras de longitud l en cands[pos:pos+l]
                # Para evitar 3^l explosivo, filtramos con prefijos si es posible
                def generate_valid(idx, cur_str):
                    if idx == l:
                        if cur_str in word_set:
                            yield cur_str
                        return
                    for ch in cands[pos + idx]:
                        yield from generate_valid(idx + 1, cur_str + ch)
                        
                for valid_word in generate_valid(0, ""):
                    word_score = len(valid_word) * len(valid_word) # favorecer palabras mas largas
                    new_beam.append((pos + l, words + [valid_word], score + word_score))
                    
    # Podar beam
    new_beam.sort(key=lambda x: -x[2])
    # Filtrar unicos por (pos, palabras)
    seen = set()
    filtered = []
    for item in new_beam:
        key = (item[0], " ".join(item[1]))
        if key not in seen:
            seen.add(key)
            filtered.append(item)
            if len(filtered) >= BEAM_WIDTH:
                break
    beam = filtered
    
    # Imprimir mejores candidatos que hayan alcanzado pos > 50
    high_pos = [item for item in beam if item[0] >= 50]
    if high_pos:
        best = high_pos[0]
        print(f"Step {step}: Reach pos {best[0]} | Score {best[2]} | Text: {' '.join(best[1])}")
        if best[0] >= 85:
            print("\n*** CAMINO CASI COMPLETO ALCANZADO ***")
            for top in high_pos[:10]:
                print(f"Pos {top[0]}: {' '.join(top[1])}")
            break

