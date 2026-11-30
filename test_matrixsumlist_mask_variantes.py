m_str = "matrixsumlist"
m_bytes = m_str.encode('ascii')
m_bits_91 = ""
for b in m_bytes:
    bits = bin(b)[2:].zfill(8)
    m_bits_91 += bits[1:] # 7 bits

assert len(m_bits_91) == 91
print(f"Máscara 91-bit de matrixsumlist: {m_bits_91.count('1')} unos, {m_bits_91.count('0')} ceros.")

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
base_map = {'o': '0'}
for i in range(1, 10):
    base_map[chr(ord('a') + i - 1)] = str(i)

# Mode A: 0 in mask -> replace with '0'
digs_zeroed = "".join([base_map[dbbi[i]] if m_bits_91[i] == '1' else '0' for i in range(91)])
print("\nMode A (zeros inserted at mask=0):")
print(digs_zeroed)

# Mode B: 1 in mask -> replace with '0'
digs_zeroed_b = "".join(['0' if m_bits_91[i] == '1' else base_map[dbbi[i]] for i in range(91)])
print("\nMode B (zeros inserted at mask=1):")
print(digs_zeroed_b)

# Mode C: Delete the 35 characters where mask == '0' -> leaves 56 characters
s56 = "".join([dbbi[i] for i in range(91) if m_bits_91[i] == '1'])
print(f"\nMode C (delete where mask=0, len {len(s56)}):")
print(s56)

# Mode D: Delete the 56 characters where mask == '1' -> leaves 35 characters
s35 = "".join([dbbi[i] for i in range(91) if m_bits_91[i] == '0'])
print(f"\nMode D (delete where mask=1, len {len(s35)}):")
print(s35)

