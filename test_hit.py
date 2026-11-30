import coincurve, hashlib

res = b'\x158\xc5\xaa\xfc\xf4\xf4\xab\x8b\x1a2&Se\xdc\xc5!\xc9\xdcw*\xe2\xd9nAy1\xeb\xf8\xd6]\xb2\x99\xed\x8dS\xbeBh\xc1Vq?-\x15\xfb\xcc\xcbP\xb3e~`\xaa\x977\x80\xf8\x99\xad\xac\x80\xfa\xe7\xd7\xa9\xec\x05a\xed"\x91\xd6\xc3j\xber\x88\xb8'
print('Len:', len(res))

TARGET_H160_HALF = bytes.fromhex('a9553269572a317e39f0f518cb87c1a0ee1dbae4')

k1 = res[:32]
k2 = res[32:64]
print('k1:', k1.hex())
print('k2:', k2.hex())

for idx, k in enumerate([k1, k2]):
    p = coincurve.PrivateKey(k)
    pub_u = p.public_key.format(compressed=False)
    pub_c = p.public_key.format(compressed=True)
    h_u = hashlib.new('ripemd160', hashlib.sha256(pub_u).digest()).digest()
    h_c = hashlib.new('ripemd160', hashlib.sha256(pub_c).digest()).digest()
    print(f'Key {idx+1} h_u:', h_u.hex())
    print(f'Key {idx+1} h_c:', h_c.hex())
    if h_u == TARGET_H160_HALF or h_c == TARGET_H160_HALF:
        print('MATCH HALF!')
