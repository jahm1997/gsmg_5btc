#!/usr/bin/env python3
"""
Experimento 358 — Movimiento 1: Poda DFS de Inserción de Ceros en tail_64 (dbbi[27:]).

Fundamento Matemático:
1. tail_64 = 'egebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe' (64 chars).
2. Empieza por 'e' (dígito 5). Con z=0 (L=64), el byte líder es 0x0c/0x0d (no imprimible).
3. Demostración analítica de longitudes con byte líder imprimible:
   - z = 1 (L = 65): byte líder = 0x79 = 'y' (exactamente la inicial de 'yellowblueprimes' o 'yinyang')
   - z = 8 (L = 72): byte líder = 0x48 = 'H'
   - z = 13 (L = 77): byte líder = 0x6e = 'n'
   - z = 3 (L = 67): byte líder = 0x2f = '/'
4. El DFS construye el número de izquierda a derecha. Cada dígito fijado determina log2(10)/8 = 0.415 bytes.
   Si cualquier byte determinado no es un byte admisible (imprimible 32..126, \n=10, \r=13, DEL=127),
   se poda la rama entera inmediatamente.
5. Todo candidato que complete la longitud se prueba contra los 3 candados AES (salph_inner, p32_trailing, cosmic)
   y contra las wallets Half y Lucy.
6. Control positivo: agda sin ceros re-encuentra 'lastwordsbeforearchichoice'.
"""

import os
import sys
import hashlib
import binascii
from Crypto.Cipher import AES
import ecdsa

sys.stdout.reconfigure(encoding="utf-8")

TAIL_64 = "egebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
MAPA = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
POW10 = [10 ** i for i in range(200)]

# Candados AES
CANDADOS = {
    'salph_inner': {
        'salt': bytes.fromhex('3ab585348552415d'),
        'ct': bytes.fromhex('8705f013d80921008779953bf68bcfcb2f08575027582b6bca501bca264decd210e3beac94f066b1d44c8cb5f98884d623258ffb4e8c1482ef3b4be289e6eb2d1f435fb0800c73295fc3bbca0c93a0cb')
    },
    'p32_trailing': {
        'salt': bytes.fromhex('b45a5e3d827593ca'),
        'ct': bytes.fromhex('9efd1e4c7d0d0f5ee66b537c35e69e4695079a0b12bc88eb62d8816f5686be6cfb16e4313fa48c26f0eb5e8d8ee29bc1e5f8f822184a45050f22f77c3a078027a00f22ea891041c2c2f688e146eb493f')
    },
    'cosmic': {
        'salt': bytes.fromhex('2d3f6fe06dc950e6'),
        'ct': binascii.unhexlify(
            '35368a33fae68222ebdfaa87da6a60dbfaeb66014ba361f6c77bb32a93fb5f25a7431e2ec2cfa0303ba4128ba741bd3122c366ffef616eb88390c50d53c306d15b2259eb4dfc9497e69f88461fbf41d6b0542ab77f7c461bdca5968233b8214f'
        )
    }
}

TARGET_HASH160 = {
    'Half': bytes.fromhex('a9553269572a317e39f0f518cb87c1a0ee1dbae4'),
    'Lucy': bytes.fromhex('4bc468447fe1b048ad030a2f9a125478eabc4ed6')
}

def evp_bytes_to_key(password: bytes, salt: bytes, key_len=32, iv_len=16, md='sha256'):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i:
            h.update(d_i)
        h.update(password)
        h.update(salt)
        d_i = h.digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def test_aes(cand_bytes):
    for cname, cdata in CANDADOS.items():
        for pw in [cand_bytes, hashlib.sha256(cand_bytes).hexdigest().encode('utf-8')]:
            for md in ['sha256', 'md5']:
                k, iv = evp_bytes_to_key(pw, cdata['salt'], key_len=32, iv_len=16, md=md)
                try:
                    c = AES.new(k, AES.MODE_CBC, iv)
                    pt = c.decrypt(cdata['ct'])
                    pad_len = pt[-1]
                    if 1 <= pad_len <= 16 and pt[-pad_len:] == bytes([pad_len]) * pad_len:
                        return cname, pt[:-pad_len]
                except Exception:
                    pass
    return None, None

def _tramos(L):
    lo, hi = POW10[L - 1], POW10[L] - 1
    out = []
    while lo <= hi:
        b = (lo.bit_length() + 7) // 8
        tope = min(hi, (1 << (8 * b)) - 1)
        out.append((lo, tope, b))
        lo = tope + 1
    return out

def es_admisible(byte_val):
    # ASCII imprimible (32..126), tab (9), salto (10, 13), DEL (127)
    return (32 <= byte_val <= 126) or byte_val in (9, 10, 13, 127)

def dfs_buscar_ceros(D, z, rmin, rmax, B):
    n = len(D)
    L = n + z
    nodos = 0
    soluciones = []
    
    # Estado: (digitos_totales, digitos_consumidos, ceros_puestos, prefijo, bytes_revisados)
    pila = [(1, 1, 0, int(D[0]), 0)]
    
    while pila:
        digs, cons, ceros, P, prev_b = pila.pop()
        nodos += 1
        
        # Poda por rango [rmin, rmax]
        falta = L - digs
        n_min = P * POW10[falta]
        n_max = (P + 1) * POW10[falta] - 1
        if n_max < rmin or n_min > rmax:
            continue
            
        # Poda por bytes determinados
        v_lo = n_min >> (8 * B)
        v_hi = n_max >> (8 * B)
        if v_lo != 0 or v_hi != 0:
            continue
            
        # Bytes fijos en este intervalo
        shift_bits = 8 * B
        poda = False
        bytes_ok = prev_b
        
        for k in range(prev_b + 1, B + 1):
            s = shift_bits - 8 * k
            byte_lo = (n_min >> s) & 0xFF
            byte_hi = (n_max >> s) & 0xFF
            if byte_lo == byte_hi:
                if not es_admisible(byte_lo):
                    poda = True
                    break
                bytes_ok = k
            else:
                break
                
        if poda:
            continue
            
        # Si completamos todos los dígitos
        if digs == L:
            if cons == n and ceros == z:
                # Extraer bytes
                h = hex(P)[2:]
                if len(h) % 2: h = '0' + h
                b_cand = bytes.fromhex(h)
                if all(es_admisible(b) for b in b_cand):
                    soluciones.append((P, b_cand))
            continue
            
        # Ramificación: insertar el siguiente dígito de D o insertar un cero '0'
        # Opción 1: siguiente dígito de D (si quedan)
        if cons < n:
            sig_d = int(D[cons])
            pila.append((digs + 1, cons + 1, ceros, P * 10 + sig_d, bytes_ok))
            
        # Opción 2: insertar un cero '0' (si quedan disponibles)
        if ceros < z:
            pila.append((digs + 1, cons, ceros + 1, P * 10, bytes_ok))
            
    return nodos, soluciones

def main():
    print("=" * 80)
    print("EXPERIMENTO 358: PODA DFS DE CEROS EN TAIL_64 (dbbi[27:])")
    print("=" * 80)
    
    # 0. Control Positivo con agda
    print("\n--- CONTROL POSITIVO: agda (63 chars) con 3 ceros removidos ---")
    agda_orig = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
    agda_sin_o = agda_orig.replace('o', '')
    D_agda = "".join(MAPA[c] for c in agda_sin_o)
    assert len(D_agda) == 60
    
    agda_encontrado = False
    for rmin, rmax, B in _tramos(63):
        nodos, sols = dfs_buscar_ceros(D_agda, 3, rmin, rmax, B)
        for P, b_res in sols:
            txt = b_res.decode('ascii', errors='ignore')
            if txt == "lastwordsbeforearchichoice":
                agda_encontrado = True
                print(f"  [+] Control Positivo VERIFICADO: Re-encontrado '{txt}' ({nodos} nodos visitados)")
                break
    assert agda_encontrado, "El control positivo falló!"

    # 1. Ejecución sobre tail_64
    D_tail = "".join(MAPA[c] for c in TAIL_64)
    print(f"\ntail_64 dígitos base: {len(D_tail)} ({D_tail[:20]}...)")
    
    # Probamos las ventanas vivas z = 1, 3, 8, 13 (y ampliamos hasta z = 10)
    ventanas_z = [1, 3, 8, 13, 2, 4, 5, 6, 7, 9, 10]
    total_soluciones = 0
    
    for z in ventanas_z:
        L = len(D_tail) + z
        print(f"\n[+] Analizando z = {z} ceros (Longitud total L = {L})...")
        tramos = _tramos(L)
        nodos_totales_z = 0
        sols_z = []
        
        for rmin, rmax, B in tramos:
            nodos, sols = dfs_buscar_ceros(D_tail, z, rmin, rmax, B)
            nodos_totales_z += nodos
            if sols:
                sols_z.extend(sols)
                
        print(f"    Nodos visitados: {nodos_totales_z:,} | Soluciones encontradas: {len(sols_z)}")
        
        for P, b_cand in sols_z:
            total_soluciones += 1
            txt = "".join(chr(b) if 32 <= b <= 126 else f"\\x{b:02x}" for b in b_cand)
            print(f"    >>> CANDIDATO z={z}: {txt}")
            
            # Evaluar en candados AES
            cname, pt = test_aes(b_cand)
            if cname:
                print(f"    [🚨 ALERTA CANDADO AES ABIERTO! 🚨] Candado: {cname}")
                print(f"    Plaintext: {pt}")
                
            # Evaluar como clave privada elíptica
            if len(b_cand) == 32:
                p_int = int.from_bytes(b_cand, 'big')
                if 1 <= p_int < 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141:
                    sk = ecdsa.SigningKey.from_secret_exponent(p_int, curve=ecdsa.SECP256k1)
                    vk = sk.verifying_key
                    h_u = hashlib.new('ripemd160', hashlib.sha256(b'\x04' + vk.to_string()).digest()).digest()
                    h_c = hashlib.new('ripemd160', hashlib.sha256((b'\x02' if vk.to_string()[-1] % 2 == 0 else b'\x03') + vk.to_string()[:32]).digest()).digest()
                    if h_u in TARGET_HASH160.values() or h_c in TARGET_HASH160.values():
                        print(f"    [🚨 ALERTA WALLET BITCOIN COLISIONADA! 🚨]")

    print("\n" + "=" * 80)
    print(f"RESULTADO FINAL EXP 358: {total_soluciones} candidatos encontrados a través de poda DFS.")
    print("=" * 80)

if __name__ == "__main__":
    main()

