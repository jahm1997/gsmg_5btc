"""
FÓRMULA 18: La Factorización Sagrada de los 18 Primos Supervivientes (765 = 45 x 17)
GSMG.IO 5 BTC Puzzle
"""

def verificar_formula_18():
    # 1. Los 18 primos supervivientes de dbbi
    surv_primes = [2, 5, 11, 17, 19, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 83, 89]
    assert len(surv_primes) == 18
    
    suma_18_primos = sum(surv_primes)
    assert suma_18_primos == 765, f"Error: suma es {suma_18_primos}"
    
    # 2. Los 6 primos discordantes (separadores de espacio 32)
    disc_primes = [3, 7, 13, 23, 73, 79]
    assert len(disc_primes) == 6
    suma_disc_primos = sum(disc_primes)
    assert suma_disc_primos == 198
    
    # Suma total de los 24 primos
    suma_total_24 = suma_18_primos + suma_disc_primos
    assert suma_total_24 == 963
    
    # 3. Factorización con el Puntero Amarillo (45) y el valor SalPhaseIon de 'i' (17)
    PUNTERO_AMARILLO = 45
    VALOR_I = 17 # 'i' = 17 en SalPhaseIon (primo 83, inicio de Fragmento 6 'ia')
    
    producto_sagrado = PUNTERO_AMARILLO * VALOR_I
    assert producto_sagrado == suma_18_primos, f"Error: {producto_sagrado} != {suma_18_primos}"
    
    print("==================================================================")
    print("FÓRMULA 18: FACTORIZACIÓN SAGRADA DE LOS 18 PRIMOS (100% VERIFICADA)")
    print("==================================================================")
    print(f"1. Suma de los 18 Primos Supervivientes: {suma_18_primos}")
    print(f"2. Suma de los 6 Primos Discordantes:   {suma_disc_primos}")
    print(f"   Suma Total de los 24 Primos:          {suma_total_24} (484 Azules + 479 Amarillos)")
    print("------------------------------------------------------------------")
    print(f"3. Factorización Exacta con el Puntero Amarillo:")
    print(f"   45 (Puntero Amarillo) x 17 (Valor SalPhaseIon 'i') = {producto_sagrado}")
    print("   ¡COINCIDENCIA EXACTA CON LA SUMA DE LOS 18 PRIMOS SUPERVIVIENTES!")
    print("==================================================================")

if __name__ == "__main__":
    verificar_formula_18()

