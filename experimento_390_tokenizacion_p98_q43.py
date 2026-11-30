# experimento_390_tokenizacion_p98_q43.py
import sys

P_98 = "hgbhbhfhehgebdfhaffdfhafdihbgehccgefeafhbafbhehggfhffcefhcdfhfefhgebcehfhehhhecbfaeffbceecfbfgfhge"
Q_43 = "cihhhfgbgdffgcibefhgigdfhieegbfcihcdcehecd"

def to_digits(s):
    return [ord(c) - ord('a') + 1 for c in s]

def tokenize_vic(digits, esc1=7, esc2=9):
    tokens = []
    i = 0
    while i < len(digits):
        d = digits[i]
        if d in (esc1, esc2):
            if i + 1 < len(digits):
                tokens.append((d, digits[i+1]))
                i += 2
            else:
                tokens.append((d, None))
                i += 1
        else:
            tokens.append((d,))
            i += 1
    return tokens

tokens_P = tokenize_vic(to_digits(P_98))
tokens_Q = tokenize_vic(to_digits(Q_43))

print(f"P_98 (98 chars): {len(tokens_P)} tokens. Tokens incompletos: {[t for t in tokens_P if len(t)==2 and t[1] is None]}")
print(f"Q_43 (43 chars): {len(tokens_Q)} tokens. Tokens incompletos: {[t for t in tokens_Q if len(t)==2 and t[1] is None]}")

print("\nTokens de P_98:")
print(tokens_P)
print(f"Total tokens P_98: {len(tokens_P)}")

print("\nTokens de Q_43:")
print(tokens_Q)
print(f"Total tokens Q_43: {len(tokens_Q)}")

# Veamos si P_98 tiene exactamente una longitud de mensaje conocida:
# len(tokens_P) es:
print(f"\nLongitud de tokens de P_98: {len(tokens_P)}")

