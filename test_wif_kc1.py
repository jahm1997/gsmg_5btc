import base58
import hashlib
import ecdsa

wif = "5K2byJMssxFKuTgnk9YQjpBz5FhkwwF2LaZoAyTus8HjGEpz8AT"
raw = base58.b58decode_check(wif)
prefix = raw[0]
priv_bytes = raw[1:33]
print(f"WIF: {wif}")
print(f"Prefix: {hex(prefix)}")
print(f"Priv key hex: {priv_bytes.hex()}")

# Derivar direccion no comprimida (empieza por 5 -> uncompressed)
sk = ecdsa.SigningKey.from_string(priv_bytes, curve=ecdsa.SECP256k1)
vk = sk.get_verifying_key()
pub_uncomp = b"\x04" + vk.to_string()
h160_uncomp = hashlib.new('ripemd160', hashlib.sha256(pub_uncomp).digest()).digest()
addr_uncomp = base58.b58encode_check(b"\x00" + h160_uncomp).decode()

# Comprimida
x = vk.to_string()[:32]
y_last = vk.to_string()[-1]
pub_comp = (b"\x02" if y_last % 2 == 0 else b"\x03") + x
h160_comp = hashlib.new('ripemd160', hashlib.sha256(pub_comp).digest()).digest()
addr_comp = base58.b58encode_check(b"\x00" + h160_comp).decode()

print(f"Direccion Bitcoin (uncompressed): {addr_uncomp}")
print(f"Direccion Bitcoin (compressed): {addr_comp}")

