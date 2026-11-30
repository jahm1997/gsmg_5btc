pt = b'Kn\xcf\x86\x0b.\xc9\xa8\xe0\xf9"\x91V\x0fA\x90\x0b2>\xc2\xa98\xb7G\x13\xd9\'6P\xb2SK\xa9\xc2p\xff\xf2\xdcQ\xb6\x7f\x9bm\xb2\xa6\xd8y\xf0\xf0J\x8b(\xf2\xee\xfa\xb5\x15R\xfe1\x08\xe2\xa4\xcf\x93\x86\xed\x02\xba\x8d`7\xc9\n*\xd4\x85\xb0\xa1'
printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
print("Length:", len(pt))
print("Printable count:", printable)
print("Ratio:", printable / len(pt))
# Check if it could be base58 WIF
try:
    s = pt.decode('ascii')
    print("Decodes as ascii:", s)
except Exception as e:
    print("Cannot decode as ascii:", e)

