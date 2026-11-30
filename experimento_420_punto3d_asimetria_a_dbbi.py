# experimento_420_punto3d_asimetria_a_dbbi.py
import sys
from collections import Counter

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

cnt_dbbi = Counter(dbbi)
print("Frecuencias en dbbi (91 letras a..i):")
for ch, c in sorted(cnt_dbbi.items()):
    val = ord(ch) - ord('a')
    print(f"  '{ch}' (val {val}): {c:2d} veces ({c/91*100:4.1f}%)")

# Las posiciones donde aparece 'a':
a_positions = [i for i, ch in enumerate(dbbi) if ch == 'a']
print(f"\nPosiciones exactas de 'a': {a_positions}")
for p in a_positions:
    print(f"  Pos {p:2d}: M91[{p}] = '{M91[p]}', dbbi[{p}] = '{dbbi[p]}'")

# Correlacion con ajedrez:
# En el tablero VIC de Fase 3.2:
# FUBCDORA. LETHINGKY MVPS.JQZXW
# 'a' corresponde a la letra 'A' en la fila 0 de FUBCDORA (o al valor 0 / 1).
# Las casillas de ajedrez con 'a' son las columnas 'a'.
# En un tablero 14x14, las columnas van de 'a' a 'n'.
print("\nAnalisis de correlacion completado.")

