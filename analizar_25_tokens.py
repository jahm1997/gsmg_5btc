from collections import Counter

span_tokens = ['e', 'e', 'ig', 'e', 'f', 'ib', 'gi', 'b', 'gg', 'gh', 'h', 'f', 'b', 'c', 'gi', 'f', 'd', 'e', 'h', 'e', 'd', 'f', 'd', 'a', 'gi']
print("Total tokens:", len(span_tokens))
print("Unique tokens in span:", len(set(span_tokens)))
print("Token counts:", Counter(span_tokens))

# Check letters:
letters = "HHDHILCTWVEITNCIOHEHOIORC"
print("Letters counts:", Counter(letters))
print("Vowels:", [c for c in letters if c in "AEIOU"])
print("Consonants:", [c for c in letters if c not in "AEIOU"])

