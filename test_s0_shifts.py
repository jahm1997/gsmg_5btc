# Test Caesar shifts on s0
s0 = "VOZIJBDTIQBRGVEOMZNBCYOUWONXCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

# Load a wordlist of common English words
common_words = [
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "HIS", "FROM", "THEY",
    "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE", "THEIR", "WHAT", "OUT", "ABOUT",
    "WHO", "GET", "WHICH", "GO", "ME", "WHEN", "MAKE", "CAN", "LIKE", "TIME", "NO", "JUST", "HIM",
    "KNOW", "TAKE", "PEOPLE", "INTO", "YEAR", "YOUR", "GOOD", "SOME", "COULD", "THEM", "SEE", "OTHER",
    "THAN", "THEN", "NOW", "LOOK", "ONLY", "COME", "ITS", "OVER", "THINK", "ALSO", "BACK", "AFTER",
    "USE", "TWO", "HOW", "OUR", "WORK", "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE",
    "ANY", "THESE", "GIVE", "DAY", "MOST", "US", "KEYS", "HALF", "LUCY", "FIND", "CODE", "DOOR",
    "OPEN", "PASS", "WORD", "TRUE", "LIFE", "LIVE", "FUND", "FUNDS", "FREE", "GOLD", "COIN", "MINE",
    "BITCOIN", "PRIVATE", "SECRET", "SOLVE", "SOLVER", "WINNER", "PRIZE", "BLOCK", "CHAIN", "SATOSHI"
]

print("=== CAESAR SHIFTS ON S0 ===")
for shift in range(26):
    shifted = "".join(chr(ord('A') + ((ord(c) - ord('A') + shift) % 26)) for c in s0)
    found_words = [w for w in common_words if len(w) >= 4 and w in shifted]
    if found_words:
        print(f"Shift +{shift:02d}: {found_words} -> {shifted}")
