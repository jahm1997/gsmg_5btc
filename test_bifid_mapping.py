with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt', 'r', encoding='utf-8') as f:
    sopa = f.read().strip()

parts = sopa.split('z')
sec0 = parts[0]
dbbi = sec0[:91]
faed = sec0[91+104:]

# Mapeo Bifid canónico según Issue #15 / #69:
# D=0, B=1, I=2, F=3, H=4, C=5, E=6, G=7, A=8, K=9
mapping = {
    'd': '0',
    'b': '1',
    'i': '2',
    'f': '3',
    'h': '4',
    'c': '5',
    'e': '6',
    'g': '7',
    'a': '8',
    'k': '9'
}

digits_dbbi = "".join(mapping[c] for c in dbbi)
print(f"dbbi en dígitos ({len(digits_dbbi)}):")
print(digits_dbbi)

digits_faed = "".join(mapping[c] for c in faed)
print(f"\nfaed en dígitos ({len(digits_faed)}):")
print(digits_faed[:100], "...")

# Probar interpretar como base-10 a hex o base-9 a hex
num_dbbi_10 = int(digits_dbbi)
hex_dbbi_10 = hex(num_dbbi_10)[2:]
print(f"\ndbbi como decimal -> hex ({len(hex_dbbi_10)} hex chars):")
print(hex_dbbi_10)

try:
    bytes_dbbi_10 = bytes.fromhex(hex_dbbi_10 if len(hex_dbbi_10)%2==0 else "0"+hex_dbbi_10)
    print(f"bytes_dbbi ({len(bytes_dbbi_10)}B):", bytes_dbbi_10)
    print("ASCII:", bytes_dbbi_10.decode('utf-8', errors='ignore'))
except Exception as e:
    print("Error bytes:", e)

# Probar dbbi en base 9 (ya que solo usa a..i = 9 simbolos!)
num_dbbi_9 = int(digits_dbbi, 9)
hex_dbbi_9 = hex(num_dbbi_9)[2:]
print(f"\ndbbi como base-9 -> hex ({len(hex_dbbi_9)} hex chars):")
print(hex_dbbi_9)
try:
    bytes_dbbi_9 = bytes.fromhex(hex_dbbi_9 if len(hex_dbbi_9)%2==0 else "0"+hex_dbbi_9)
    print(f"bytes_dbbi_9 ({len(bytes_dbbi_9)}B):", bytes_dbbi_9)
    print("ASCII:", bytes_dbbi_9.decode('utf-8', errors='ignore'))
except Exception as e:
    print("Error base-9 bytes:", e)

