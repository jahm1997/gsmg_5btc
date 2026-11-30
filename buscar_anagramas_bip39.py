from collections import Counter

target_str = "HHDHILCTWVEITNCIOHEHOIORC"
target_counts = Counter(target_str)

def can_form(word, pool):
    wc = Counter(word)
    return all(pool[c] >= wc[c] for c in wc)

def subtract_word(word, pool):
    new_pool = pool.copy()
    for c in word:
        new_pool[c] -= 1
    return new_pool

with open('puzzles/gsmg_5btc/bip39_english.txt', 'r', encoding='utf-8') as f:
    bip39_words = [line.strip().upper() for line in f if line.strip()]

valid_bip39 = [w for w in bip39_words if can_form(w, target_counts)]
print(f"BIP39 words formable: {len(valid_bip39)}")
print(", ".join(sorted(valid_bip39)[:30]))

# Recursive solver for exact anagrams
results = []
def find_anagrams(pool, current_phrase, min_len=3):
    total_left = sum(pool.values())
    if total_left == 0:
        results.append(" ".join(current_phrase))
        return
    for w in valid_bip39:
        if len(w) >= min_len and can_form(w, pool):
            # enforce alphabetical order to avoid duplicate permutations
            if not current_phrase or w >= current_phrase[-1]:
                find_anagrams(subtract_word(w, pool), current_phrase + [w], min_len)

find_anagrams(target_counts, [], min_len=4)
print(f"Exact anagrams found: {len(results)}")
for r in results[:20]:
    print(" ->", r)

