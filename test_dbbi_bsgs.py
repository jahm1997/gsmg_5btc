import coincurve

# Target uncompressed Q:
TARGET_PUB_UNCOMPRESSED = bytes.fromhex("04f4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a4649c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559")
Q_target = coincurve.PublicKey(TARGET_PUB_UNCOMPRESSED)

k_candidates = [
    # Exp 675 scalar
    int("9768e50317b418183f52ba501389f882a8f28ebff1a9f34d53f5871df35dbb03", 16),
]

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

# Standard Base 9: a..i -> 0..8
digs_08 = ''.join([str(ord(c) - ord('a')) for c in dbbi])
n_b9_08 = int(digs_08, 9)

# Bijective Base 9: a..i -> 1..9 (value = sum d_i * 9^(N - 1 - i))
n_b9_bij = 0
for c in dbbi:
    val = ord(c) - ord('a') + 1
    n_b9_bij = n_b9_bij * 9 + val

SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

k_candidates.append(n_b9_08 % SECP_N)
k_candidates.append(n_b9_bij % SECP_N)
k_candidates.append((SECP_N - (n_b9_08 % SECP_N)) % SECP_N)
k_candidates.append((SECP_N - (n_b9_bij % SECP_N)) % SECP_N)

# Also sliding 256-bit windows of n_b9
for shift in range(0, 33, 4):
    k_candidates.append(((n_b9_08 >> shift) & ((1 << 256) - 1)) % SECP_N)
    k_candidates.append(((n_b9_bij >> shift) & ((1 << 256) - 1)) % SECP_N)

print(f"Total base scalars to check: {len(k_candidates)}")

SECP_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F

for idx, k_base in enumerate(k_candidates):
    if k_base == 0: continue
    P_base = coincurve.PrivateKey(k_base.to_bytes(32, 'big')).public_key
    if Q_target.format(compressed=False) == P_base.format(compressed=False):
        print(f"🎉 EXACT HIT on candidate {idx}: k = {hex(k_base)}")
        break
    
    p_bytes = bytearray(P_base.format(compressed=False))
    y_int = int.from_bytes(p_bytes[33:65], 'big')
    neg_y = (SECP_P - y_int) % SECP_P
    neg_p_bytes = p_bytes[:33] + neg_y.to_bytes(32, 'big')
    neg_P_base = coincurve.PublicKey(bytes(neg_p_bytes))
    
    Q_diff = coincurve.PublicKey.combine_keys([Q_target, neg_P_base])

print("Direct base check completed. No zero-offset hit.")
