from collections import Counter

target_str = "HHDHILCTWVEITNCIOHEHOIORC"
target_counts = Counter(target_str)

# Common words to test
common_words = [
    "WITH", "WHITE", "WHICH", "WATCH", "WHERE", "WHEN",
    "THE", "THIS", "THAT", "THEIR", "THERE", "THESE", "THEN",
    "HINT", "NOTE", "HERE", "EVEN", "SOVIET", "FOUR", "THEM",
    "LOVE", "LIVE", "COIN", "HERO", "RICH", "CHILD", "HOLD",
    "TIME", "INTO", "OVER", "EVER", "OTHER", "NORTH", "SOUTH",
    "CODE", "HIDE", "HIDDEN", "CHEST", "CHAIN", "CHOICE",
    "HONOR", "TRUTH", "WORLD", "ORDER", "POINT", "YIN", "YANG",
    "ROTH", "ROTHSCHILD", "ROTTERDAM", "HOLLAND", "DUTCH",
    "LUCY", "HALF", "BETTER", "DOOR", "MORE", "ONCE", "TWICE"
]

def can_form(word, pool):
    wc = Counter(word)
    return all(pool[c] >= wc[c] for c in wc)

def subtract_word(word, pool):
    new_pool = pool.copy()
    for c in word:
        new_pool[c] -= 1
    return new_pool

candidates = [w for w in common_words if can_form(w, target_counts)]
print("Words that can be formed from target pool:")
print(", ".join(sorted(candidates)))

# Find 2-word and 3-word combinations
print("\nMulti-word combinations:")
for w1 in candidates:
    pool1 = subtract_word(w1, target_counts)
    for w2 in candidates:
        if can_form(w2, pool1):
            pool2 = subtract_word(w2, pool1)
            for w3 in candidates:
                if can_form(w3, pool2):
                    rem = "".join(sorted([c*count for c, count in pool2.items() if count > 0]))
                    rem_after = subtract_word(w3, pool2)
                    rem_str = "".join(sorted([c*count for c, count in rem_after.items() if count > 0]))
                    if len(rem_str) <= 8:
                        print(f"[{w1} + {w2} + {w3}] Remaining ({len(rem_str)}): {rem_str}")

