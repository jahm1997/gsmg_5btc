# experimento_404_decodificador_puente_youwon.py
import sys

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

AZ = "abcdefghijklmnopqrstuvwxyz"

cands = []
for k in range(91):
    m_val = ord(M91[k].upper()) - ord('A')
    d_val = ord(dbbi[k].lower()) - ord('a')
    base_val = (d_val - m_val) % 26
    cands.append([AZ[(base_val + shift) % 26] for shift in [0, 9, 18]])

# Carguemos una lista de palabras en ingles
common_words = set([
    "you", "won", "guy", "to", "the", "and", "key", "keys", "seed", "seeds", "pass", "word",
    "password", "quit", "desk", "terminal", "choice", "yin", "yang", "half", "better", "private",
    "public", "find", "hash", "text", "enter", "matrix", "open", "door", "source", "wallet",
    "coins", "live", "funds", "need", "take", "make", "true", "give", "away", "game", "over",
    "play", "player", "ready", "one", "zero", "solve", "solved", "check", "point", "go", "get",
    "now", "here", "look", "see", "eyes", "front", "back", "next", "step", "last", "first",
    "two", "four", "ten", "sum", "list", "primes", "blue", "yellow", "red", "black", "white",
    "rabbit", "coney", "neo", "trinity", "morpheus", "oracle", "architect", "agent", "smith"
])

# Imprimamos las matrices de opciones para cada posicion desde 20 hasta 80:
print("Posiciones 20 a 76 con sus 3 opciones:")
for k in range(20, 77):
    opts = "/".join(cands[k])
    print(f"Pos {k:2d}: {opts} (M={M91[k]}, d={dbbi[k]})")

# Busquemos palabras en el enrejado de 3^N opciones:
# Usando programacion dinamica para encontrar secuencias de palabras
def search_words_at(pos, min_len=2, max_len=8):
    found = []
    def dfs_word(curr_pos, current_str):
        if len(current_str) >= min_len and current_str in common_words:
            found.append((current_str, curr_pos))
        if len(current_str) >= max_len or curr_pos >= 91:
            return
        for char in cands[curr_pos]:
            dfs_word(curr_pos + 1, current_str + char)
    dfs_word(pos, "")
    return found

print("\n--- PALABRAS ENCONTRADAS POR POSICION ---")
pos = 20
while pos < 76:
    words = search_words_at(pos, 2, 8)
    if words:
        # Mostrar palabras ordenadas por longitud
        words.sort(key=lambda x: -len(x[0]))
        print(f"Pos {pos:2d}: {[w[0] for w in words[:6]]}")
        pos += 1
    else:
        pos += 1

