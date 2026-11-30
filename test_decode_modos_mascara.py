import string

def decode(s):
    try:
        n = int(s)
        h = hex(n)[2:]
        if len(h) % 2 != 0: h = '0' + h
        b = bytes.fromhex(h)
        printable = sum(1 for byte in b if 32 <= byte <= 126)
        ratio = printable / len(b)
        text = "".join([chr(byte) if 32 <= byte <= 126 else "." for byte in b])
        return ratio, text, b
    except Exception:
        return 0, "", b""

mode_a = "4209202830000298105009820070750500758850006210048256030226033026205700320400262600972550100"
mode_b = "0020060003257000020250005705002022000002880002600000604000300700050075005039000067000005025"

rA, tA, _ = decode(mode_a)
print(f"Mode A raw: ratio={rA:.2f} | text=\"{tA}\"")

rB, tB, _ = decode(mode_b)
print(f"Mode B raw: ratio={rB:.2f} | text=\"{tB}\"")

# What about Mode C (56 chars) and Mode D (35 chars)?
# If Mode C (56 chars) is decimal:
base_map = {'o': '0'}
for i in range(1, 10):
    base_map[chr(ord('a') + i - 1)] = str(i)

s56 = "dbibbhcbihaeihbggeegehhefbadhbefcbbfccbfbegcbdbfbfigbeea"
digs_56 = "".join(base_map[c] for c in s56)
rC, tC, _ = decode(digs_56)
print(f"Mode C (56 chars) dec: ratio={rC:.2f} | text=\"{tC}\"")

s35 = "bfcbegbbeegebbbbhhbffdcgegeecifgebe"
digs_35 = "".join(base_map[c] for c in s35)
rD, tD, _ = decode(digs_35)
print(f"Mode D (35 chars) dec: ratio={rD:.2f} | text=\"{tD}\"")

