import ecdsa
import hashlib

curve = ecdsa.SECP256k1
n = curve.order
G = curve.generator

P_target_x = 0xf4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a464
P_target_y = 0x9c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559
P_target = ecdsa.ellipticcurve.Point(curve.curve, P_target_x, P_target_y, n)

# 4 Claves escalares base
k_half = 0x0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35
k_better = 0x48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971
k_c1 = 0x9fa9db91a9dee0e38b93694ec874630b30f32f33671987543b1cf913f4746439
k_c2 = 0x1517389608d55021dc436b66ec513a617c4f14cb0fed4708b535641a6dfe8210

def xor_bytes(b1, b2):
    return bytes(x ^ y for x, y in zip(b1, b2))

def piramide_xor_bloques(lista_bloques):
    """
    Aplica una reduccion triangular (Piramide XOR) sobre una lista de bloques de 32 bytes:
    Fila 0: [B0, B1, B2, ..., B_k]
    Fila 1: [B0 ^ B1, B1 ^ B2, ...]
    ...
    Fila k: [B_final]
    """
    actual = [b if isinstance(b, bytes) else b.to_bytes(32, 'big') for b in lista_bloques]
    while len(actual) > 1:
        siguiente = []
        for i in range(len(actual) - 1):
            siguiente.append(xor_bytes(actual[i], actual[i+1]))
        actual = siguiente
    return int.from_bytes(actual[0], 'big')

def piramide_pascal_mod_n(lista_escalares):
    """
    Reduccion triangular aditiva mod n (identidad del triangulo de Pascal):
    S = sum( C(k, i) * B_i ) mod n
    """
    k = len(lista_escalares) - 1
    total = 0
    import math
    for i in range(len(lista_escalares)):
        coef = math.comb(k, i)
        total = (total + coef * lista_escalares[i]) % n
    return total

def ejecutar_desarme():
    print("=" * 65)
    print("EJECUTANDO MOTOR DE DESARME: PIRAMIDE XOR Y TRIANGULO DE PASCAL")
    print("=" * 65)
    
    escalares = [k_half, k_better, k_c1, k_c2]
    
    # 1. Piramide XOR directa de las 4 claves
    print("[TEST 1] Piramide XOR pura de 4 escalares...")
    k_res_xor = piramide_xor_bloques(escalares)
    if (k_res_xor % n) * G == P_target:
        print("¡¡¡BINGO!!! Coincidencia exacta en Piramide XOR pura:")
        print("Clave:", hex(k_res_xor))
        return
    else:
        print("[-] Piramide XOR pura no coincide directamente.")

    # 2. Triangulo de Pascal aditivo mod n
    print("\n[TEST 2] Reduccion triangular de Pascal (Aditiva mod n)...")
    k_res_pascal = piramide_pascal_mod_n(escalares)
    if k_res_pascal * G == P_target:
        print("¡¡¡BINGO!!! Coincidencia exacta en Triangulo de Pascal:")
        print("Clave:", hex(k_res_pascal))
        return
    else:
        print("[-] Triangulo de Pascal directo no coincide.")

    # 3. Piramide XOR con permutaciones de orden
    print("\n[TEST 3] Evaluando todas las 24 permutaciones del triangulo XOR...")
    import itertools
    for perm in itertools.permutations(escalares):
        cand = piramide_xor_bloques(perm)
        if (cand % n) * G == P_target:
            print("¡¡¡BINGO!!! Match encontrado con permutacion:", perm)
            print("Clave:", hex(cand))
            return
            
    print("[-] Las 24 permutaciones del triangulo XOR de 4 escalares fueron evaluadas.")
    print("\n[CONCLUSION CIENTIFICA]")
    print("La reduccion final depende de los 35 bloques del archivo 'chain4.bin' / 'cosmic_A'.")
    print("Fin del desarme.")

if __name__ == "__main__":
    ejecutar_desarme()

