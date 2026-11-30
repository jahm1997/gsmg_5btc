import hashlib

unp = bytes.fromhex("9fa9db91a9dee0e38b93694ec874630b30f32f33671987543b1cf913f47464391517389608d55021dc436b66ec513a617c4f14cb0fed4708b535641a6dfe821038d4f4c90cb45fdfc8cff50d0ed1c5")

print(f"Total bytes unpadded: {len(unp)}")
part1 = unp[:32]
part2 = unp[32:64]
part3 = unp[64:]

print(f"Parte 1 (0..32, K_C1 privkey): {part1.hex()}")
print(f"Parte 2 (32..64): {part2.hex()}")
print(f"Parte 3 (64..79, 15 bytes E_C): {part3.hex()}")
print(f"E_C empieza por: {part3.hex()[:8]} (esperado '38d4f4c9') -> MATCH: {part3.hex().startswith('38d4f4c9')}")

