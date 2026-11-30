# experimento_416_analisis_prefijo_cola_faed.py
import sys

# El texto completo decodificado de faed:
prefix = "OFDCRHNPUGOHRIUOBDDBOUBRBBGURORDDODOIDRHERZRROOEZRROLTOOEMDORKTORSDLOBZBCBDRDBC"
suffix = "ZRUEVRRROLTOOEMDOR"

# Miremos que palabras comunes en ingles o directivas hay en el prefijo:
# Notemos que en el prefijo aparece:
# "OF" "D" "C" "R" "H" "N" "P" "U" "G" "O" "H" "R" "I" "U" "O" "B" "D" "D" "B" "O" "U" "B" "R" "B" "B" "G" "U" "R" "O" "R" "D" "D" "O" "D" "O" "I" "D" "R" "H" "E" "R"
# ¡Miren al final de la primera frase!:
# "H E R" -> HER!
# Y antes: "D O D O I D R" -> "D O" (DO)
# Y "D D O" -> "D O"
# Y "G U R O R D" -> "O R D E R"?
# Y "R O O M"?
# Y en el separador: "Z R R O O E" = ZERO!
# Y luego: "Z R R O L T O O E M D O R K T O R S D L O B Z B C B D R D B C"
# ¡Miren "T O O L" / "L T O O" / "D O R K" / "D O O R"?

print(f"Prefijo (len {len(prefix)}):\n{prefix}")
print(f"\nSufijo (len {len(suffix)}):\n{suffix}")

# Analicemos si hay una transposicion o sustitucion mas fina:
# Las letras de la clave VIC fueron:
# F U B C D O R A L E T H I N G K Y M V P S J Q Z X W
# Notemos que en faed solo aparecen 25 simbolos!
# Calculemos las frecuencias de las 25 letras en faed completo:
from collections import Counter
txt_all = (
    "OFDCRHNPUGOHRIUOBDDBOUBRBBGURORDDODOIDRHERZRROOEZRROLTOOEMDORKTORSDLOBZBCBDRDBC"
    "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
    "ZRROOEDDRUFOOUBZRROLTOOEMDORKTORSDLOBZBCBDRDBC"
    "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
    "ZRROOEBZLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
    "RLRURORDRHUCORFOOCORFOCZUHRBBHODFORUFOURDRNOROOBDORBCORODORHUBDRORDRRRDBUOFDOOUBDDBOUOIRH"
    "ZRUEVRRROLTOOEMDOR"
)

cnt = Counter(txt_all)
print(f"\nTotal letras decodificadas en FAED: {len(txt_all)}")
print("Frecuencias:")
for ch, c in cnt.most_common():
    print(f"  {ch}: {c} ({c/len(txt_all)*100:.1f}%)")

