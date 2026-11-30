import random

N = 10000
hits_bitc = 0
hits_fund = 0
hits_both = 0

for _ in range(N):
    rnd = ''.join(chr(97 + random.randint(0, 25)) for _ in range(149))
    h_b = 'bitc' in rnd
    h_f = 'fund' in rnd
    if h_b: hits_bitc += 1
    if h_f: hits_fund += 1
    if h_b and h_f: hits_both += 1

print(f"Ablation 149 chars (N={N}):")
print(f"  P(bitc in 149 chars): {hits_bitc}/{N} ({hits_bitc/N*100:.2f}%)")
print(f"  P(fund in 149 chars): {hits_fund}/{N} ({hits_fund/N*100:.2f}%)")
print(f"  P(both bitc and fund): {hits_both}/{N} ({hits_both/N*100:.4f}%)")
