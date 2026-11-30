import re, sys
sys.path.insert(0, ".")
sys.path.insert(0, "scratch")

from desenrollado_transposicion_vic_8x8 import best_results

english_dict = set([
    "the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his", "from",
    "they", "say", "her", "she", "will", "one", "all", "would", "there", "their", "what",
    "out", "about", "who", "get", "which", "go", "me", "when", "make", "can", "like", "time",
    "no", "just", "him", "know", "take", "people", "into", "year", "your", "good", "some",
    "could", "them", "see", "other", "than", "then", "now", "look", "only", "come", "its",
    "over", "think", "also", "back", "after", "use", "two", "how", "our", "work", "first",
    "well", "way", "even", "new", "want", "because", "any", "these", "give", "day", "most",
    "us", "is", "it", "in", "to", "of", "on", "he", "as", "at", "by", "we", "be", "or",
    "an", "if", "so", "up", "my", "do", "wins", "win", "won", "shock", "half", "lucy",
    "secret", "door", "rabbit", "white", "key", "keys", "private", "fund", "funds"
])

print("=== PALABRAS DETECTADAS EN LOS TEXTOS DE MEJOR SCORE ===")
for rank, (sc, sec_label, p_idx, f_name, a_name, dec_text) in enumerate(best_results[:30], 1):
    low = dec_text.lower()
    found_words = []
    for w in sorted(english_dict, key=len, reverse=True):
        if w in low and len(w) >= 3:
            found_words.append(w)
    if found_words:
        print(f"#{rank:02d} [{sec_label} | {a_name} | P{p_idx} | {f_name}] -> Palabras: {found_words[:6]}")
        print(f"     Texto: {dec_text}")
