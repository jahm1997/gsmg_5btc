# experimento_406_palabras_por_posicion.py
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

# Diccionario ingles basico
import urllib.request
# Usemos palabras de 2 a 8 letras generadas con una lista rica
words_common = set([
    "you", "won", "guy", "to", "pass", "word", "the", "key", "keys", "door", "open", "exit", "quit",
    "desk", "terminal", "seed", "seeds", "quick", "fast", "hash", "find", "take", "make", "press",
    "enter", "type", "command", "choice", "yin", "yang", "half", "funds", "live", "wallet", "matrix",
    "source", "system", "zero", "one", "primes", "sum", "list", "blue", "yellow", "black", "white",
    "truth", "moment", "now", "here", "run", "step", "last", "first", "next", "back", "see", "eyes",
    "solve", "solved", "rabbit", "coney", "neo", "oracle", "architect", "game", "over", "play", "ready",
    "keep", "just", "case", "manage", "crack", "cipher", "think", "part", "both", "need", "also",
    "go", "get", "in", "on", "at", "by", "of", "or", "an", "as", "is", "it", "he", "we", "be", "do",
    "no", "so", "up", "my", "me", "if", "us", "am", "id", "pm", "am"
])

print("Mapeo de palabras posibles por posicion:")
for p in range(21, 85):
    p_words = []
    for l in range(2, 6):
        if p + l <= 91:
            def gen(idx, s):
                if idx == l:
                    if s in words_common:
                        p_words.append(s)
                    return
                for c in cands[p + idx]:
                    gen(idx + 1, s + c)
            gen(0, "")
    if p_words:
        print(f"Pos {p:2d}: {p_words}")

