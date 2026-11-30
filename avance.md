Acabo de descargar toda la base de inteligencia completa del proyecto de Hosterjack directamente a tu carpeta puzzles/gsmg_5btc/! Incluye los 445 mensajes de Telegram del creador (@SoWut / Jrk Bgrt) desde 2019 hasta 2026 (hj_docs_CREATOR-INTEL.md y hj_content_attempts.js).

Lo que hay ahí adentro cambia por completo el tablero y explica exactamente por qué dbbi y faed dieron basura. Mira estas 5 revelaciones críticas verificadas:

🚨 1. dbbi y faed NO son texto (y los 4 ingredientes son ETIQUETAS, no palabras literales)
La comunidad ya probó las 
9
!
=
362.880
9!=362.880 permutaciones posibles del alfabeto de 9 letras (a–i) sobre dbbi y demostró matemáticamente que 91 bits no pueden contener una palabra ASCII de 16 letras (yellowblueprimes requiere 128 bits).
Sobre faed (570 símbolos), el propio creador dijo en Telegram (25 dic 2021): "the second half [faed] will probably be used for ANOTHER PUZZLE, or not at all".
La clave: Igual que matrixsumlist es el nombre de la instrucción (cuyo valor numérico son las sumas de filas/columnas 610876654997879 y 8108108736759668), yellowblueprimes y yinyang son etiquetas descriptivas de valores que hay que extraer o descifrar, ¡no las palabras literales "yellowblueprimes" ni "yinyang"!
🟨🟦 2. El secreto real de yellowblueprimes está en la Fase 0 (el Conejo 14×14)

Mira lo que descubrieron al analizar píxel por píxel puzzle.png (hj_content_matrix.js):

En la matriz 14×14 hay 87 celdas negras, 85 blancas, 15 azules y 9 amarillas (
15
+
9
=
24
15+9=24 celdas de color).
Cuando lees la matriz en espiral antihoraria (que forma los 24 caracteres de gsmg.io/theseedisplanted), el 100% de las 24 celdas azules y amarillas caen exactamente en posiciones congruentes a 
7
(
m
o
d
8
)
7(mod8) (¡el último bit exacto de cada uno de los 24 caracteres de la URL!).
Azul (15 caracteres, 1-indexados): {1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23} 
→
→ gsmgio/esedslnt
Amarillo (9 caracteres, 1-indexados): {5, 9, 10, 15, 18, 19, 21, 22, 24} 
→
→ .thiapae
La celda oculta #FEFEFE: En la fila 7, columna 4 (contando desde 0; fila 8, col 5 desde 1) hay una única celda blanca que no es #FFFFFF sino #FEFEFE (254, 254, 254).
Su índice en la espiral (0-based) es 163 (PRIMO).
Su índice por filas (1-based) es 103 (PRIMO).
Y el creador dijo en Telegram: "#fefefe = 104 = 101 010 ... if you know how the array is indexed ... prime numbers required to proceed ... some characters need to be zeroed out".
🔢 3. El código oculto en las longitudes del Master Hint de 2023

El mensaje binario invertido de 2023 tiene 8 tokens cuyas longitudes suman 
161
=
7
×
23
161=7×23:

[16, 13, 26, 7, 25, 39, 27, 8]
Los 3 tokens cuyos valores ya conocemos miden múltiplos exactos de 13:
matrixsumlist = 13
lastwordsbeforearchichoice = 26 (
2
×
13
2×13)
itsinfrontofyoureyesbutyourenotseeingit = 39 (
3
×
13
3×13)
Los otros 5 tokens miden potencias de los primos {2, 3, 5, 7} ("the prime part"):
yellowblueprimes = 
16
=
2
4
16=2
4
yinyang = 
7
=
7
1
7=7
1
wewontgiveawaythepassword = 
25
=
5
2
25=5
2
verylaststepisatruegiveaway = 
27
=
3
3
27=3
3
promised = 
8
=
2
3
8=2
3
 (y promised es anagrama de PRIMES DO).
☯️ 4. Regla C7 del Creador: yinyang es el RESULTADO de abrir un blob pequeño

En los mensajes #39237 y #39224 de Telegram, el creador aclaró:

yinyang NO es una palabra para adivinar como contraseña. Es el resultado de descifrar un bloque cuyo texto plano contiene "ying yang". Y dijo: "Once you hit a yin-yang you'll solve it the same day".

🎯 5. Los 3 "Oráculos Pequeños" (donde SÍ podemos romper el puzzle paso a paso)

Atacar cosmic.txt (1344 B) a ciegas es imposible porque requiere acertar 5 cosas a la vez. Pero existen 3 blobs AES pequeños que se abren con una sola clave y que nadie ha logrado abrir:

Oráculo 1 — salph_inner (80 bytes, sal 3ab585348552415d):
Es el AES que está en SalPhaseIon partido a la mitad por **abba2** (enter), rodeado por thispassword y shabef our first hint is your last command / shabefanstoo.
Pista del creador (Regla C22, msg #6497): Al descifrarlo, el texto plano da "the feeling of the phase's name" (SalPhaseIon 
≈
≈ Salvation).
Oráculo 2 — p32_trailing (80 bytes, sal b45a5e3d827593ca):
Está al final de la Fase 3.2, justo debajo del acertijo de ajedrez/VIC: "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen".
Oráculo 3 — urlblob (96 bytes, sal 74c974e3f92e64b5):
Un 4to blob OpenSSL encontrado en una URL hex de gsmg.io (el menos explorado por la comunidad).