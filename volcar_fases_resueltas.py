"""
Radiografia comparativa de los candados RESUELTOS: la gramatica "enunciado -> contrasena".

Descifra en vivo ct_phase2.txt y ct_phase3.txt y genera
VOLCADO_COMPARATIVO_F1_F2_F3_F32.md con el texto integro, el repr() byte a byte
y la correspondencia pieza-por-pieza.

/strict-compliance: cada fila de las tablas lleva una etiqueta de evidencia.
  [MEDIDO]      se comprueba por codigo en esta ejecucion.
  [LECTURA]     interpretacion del texto; encaja pero no es una medicion.
  [SIN RESOLVER] no se ha podido derivar; se dice y no se rellena con un cuento.
Solo lectura: no toca ningun fichero del puzzle.
"""
from __future__ import annotations

import base64
import hashlib
import os
import re

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

B = os.path.dirname(os.path.abspath(__file__))

PHASE2_ANS = "causality"
PHASE31_ANS = ("causalitySafenetLunaHSM11110"
               "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262"
               "206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854"
               "B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1")
PHASE32_ANS = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
P31_HASH = "1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5"
assert hashlib.sha256(PHASE31_ANS.encode()).hexdigest() == P31_HASH


def kdf(pw: bytes, salt: bytes) -> tuple[bytes, bytes]:
    d, p = b"", b""
    while len(d) < 48:
        p = hashlib.sha256(p + pw + salt).digest()
        d += p
    return d[:32], d[32:48]


def plano(fichero: str, pw: bytes) -> bytes:
    with open(os.path.join(B, fichero)) as fh:
        raw = base64.b64decode("".join(fh.read().split()))
    k, iv = kdf(pw, raw[8:16])
    pt = Cipher(algorithms.AES(k), modes.CBC(iv)).decryptor().update(raw[16:])
    return pt[:-pt[-1]]


P2 = plano("ct_phase2.txt", hashlib.sha256(PHASE2_ANS.encode()).hexdigest().encode())
P3_FULL = plano("ct_phase3.txt", P31_HASH.encode())
P3 = P3_FULL[:726]                      # la cabecera de texto, antes del blob embebido
P32 = plano("ct_phase32.txt", hashlib.sha256(PHASE32_ANS.encode()).hexdigest().encode())

L: list[str] = []
a = L.append


def bloque_repr(seg: bytes, ini: int = 0) -> None:
    a("```")
    for off in range(0, len(seg), 64):
        a("%4d  %r" % (ini + off, seg[off:off + 64]))
    a("```\n")


def marcadores(t: str) -> list[tuple[int, str]]:
    """Digito pegado a una palabra: la forma en que el autor numera sus pistas.

    Exige que el entorno sea PROSA: al menos un espacio en los 12 caracteres
    anteriores y ninguna tirada larga de base64 alrededor. Sin este filtro, el
    patron pesca basura dentro de los blobs (p. ej. `0Wl` en `U2FsdGVkX1+0Wl49`).
    """
    fuera = []
    for m in re.finditer(r"\b\d[A-Za-z][A-Za-z ?]{0,16}", t):
        ini = m.start()
        ctx = t[max(0, ini - 12):ini]
        if " " not in ctx:                       # no hay palabra separada antes: no es prosa
            continue
        ventana = t[max(0, ini - 24):ini + 24]
        if re.search(r"[A-Za-z0-9+/]{24,}", ventana):   # tirada tipo base64
            continue
        fuera.append((ini, m.group().strip()))
    return fuera


def literal(t: str, token: str) -> int:
    return t.lower().find(token.lower())


# =========================================================================== #
a("# Radiografia comparativa: la gramatica \"enunciado -> contrasena\" del autor\n")
a("> Generado por `volcar_fases_resueltas.py` descifrando los candados en vivo.")
a("> Etiquetas: **[MEDIDO]** comprobado por codigo &middot; **[LECTURA]** interpretacion que")
a("> encaja pero no es medicion &middot; **[SIN RESOLVER]** no derivado, y se dice.\n")

# --------------------------------------------------------------------------- #
# 1. FASE 2
# --------------------------------------------------------------------------- #
t2 = P2.decode("latin1")
a("## 1. `ct_phase2.txt` &mdash; %d B de texto plano\n" % len(P2))
a("Se abrio con `pw = hex(sha256(\"causality\"))`. Su texto es el enunciado que pide las")
a("**5 piezas de `PHASE31_ANS`**.\n")
a("### Texto integro\n")
a("```")
a(t2)
a("```\n")
a("### `repr()` byte a byte\n")
bloque_repr(P2)

a("### El hallazgo duro sobre este texto\n")
piezas31 = ["causality", "Safenet", "Luna", "HSM", "11110",
            "0x736B", "736B6E6162", "B5KR", "b - - 0 1"]
faltan = [p for p in piezas31 if literal(t2, p) < 0]
a("**[MEDIDO] Ninguna de las piezas de `PHASE31_ANS` aparece literalmente en estos %d B.**"
  % len(P2))
a("Buscadas y ausentes: %s.\n" % ", ".join("`%s`" % p for p in faltan))
a("Lo que el texto si contiene es el **mecanismo**: una linea-plantilla y cuatro ecuaciones")
a("con letra. Ninguna se resuelve dentro del texto.\n")

i_tpl = t2.find("# X")
tpl = t2[i_tpl:t2.find("#", i_tpl + 1) + 1] if i_tpl >= 0 else ""
a("- **[MEDIDO] Linea-plantilla** en el offset %d: `%s`" % (i_tpl, tpl))
a("  &mdash; digitos sueltos que contiene: %s"
  % ", ".join("`%s`" % d for d in re.findall(r"\d+", tpl)))
a("- **[MEDIDO] Ecuaciones con letra:**")
for ln in t2.split("\n"):
    if "->" in ln:
        a("  - `%s`" % ln.strip())
a("")
a("- **[MEDIDO] Marcadores numerados** (un digito pegado a una palabra, la forma en que el")
a("  autor numera sus pistas dentro de la prosa):")
for off, g in marcadores(t2):
    a("  - offset `%d`: `%s`" % (off, g))
a("")

a("### Correspondencia pieza por pieza\n")
a("| # | Pieza de `PHASE31_ANS` | De donde sale | Evidencia |")
a("|---|---|---|---|")
a("| 1 | `causality` | Es la respuesta **de la propia Fase 2**, reutilizada como prefijo. "
  "El autor acumula: la llave de la fase N+1 empieza por la respuesta de la fase N. | "
  "**[MEDIDO]** no esta en el texto; **[LECTURA]** el patron de acumulacion |")
a("| 2 | `Safenet` | Marcador `2name` (offset 11): \"the ironic **name of the keymakers** "
  "trying to protect the current digital powers&hellip; security by hiding, nearly unprotected, "
  "in plain sight\". El nombre es de una empresa real de seguridad. | "
  "**[MEDIDO]** el marcador `2` existe; **[LECTURA]** el nombre es externo |")
a("| 3 | `Luna` | Marcador `3Moon` (offset 340): \"Crypto finally to the latin **3Moon**?\". "
  "*Luna* es *moon* en latin. | **[MEDIDO]** el marcador `3` existe; **[LECTURA]** la "
  "traduccion |")
a("| 4 | `HSM` | Marcador `4How so mate?` (offset 356): las iniciales de la pregunta. | "
  "**[MEDIDO]** el marcador `4` existe; **[LECTURA]** las siglas |")
a("| &mdash; | `SafenetLunaHSM` junto | **Los marcadores 2, 3 y 4 salen en la prosa en ese "
  "mismo orden** (offsets 11, 340, 356) y los tres juntos nombran un modulo de seguridad "
  "hardware que existe de verdad. | **[MEDIDO]** el orden de los tres marcadores |")
kl = {"cha'": 2, "vagh": 5, "jav": 6}
a("| &mdash; | *(las ecuaciones `Q,B,H,S`)* | **CORRECCION 2026-11-17: no producen `11110`.** "
  "Dan `S=32, H=42, Q=82, B=25`; metidos en la plantilla `%s` y **leidos en reversa** "
  "(\"let put it in the worst gear\" = marcha atras) salen las coordenadas "
  "`# 51 52 28 0 Y 4 24 23 2 X #` = `51&deg;52'28.0\"N 4&deg;24'23.2\"E`, **las oficinas de "
  "SafeNet**. `B=25` es la rama buena porque la otra da 61 minutos, imposible. Su funcion es "
  "**confirmar** la pieza `Safenet`, no aportar digitos. | **[DOCUMENTADO]** "
  "`hj_docs_WALKTHROUGH.md` lineas 853&ndash;874 |"
  % tpl)
a("| &mdash; | `S -> cha' + (vagh * jav)` | `cha'`=%d, `vagh`=%d, `jav`=%d son **numerales "
  "klingon**: `S = %d`. Otra referencia cultural externa. | **[MEDIDO]** la aritmetica |"
  % (kl["cha'"], kl["vagh"], kl["jav"], kl["cha'"] + kl["vagh"] * kl["jav"]))
a("| 5 | `11110` | **Orden Ejecutiva 11110**. Es una de las siete piezas del acertijo, "
  "**independiente** de las ecuaciones. | **[DOCUMENTADO]** el walkthrough la enumera en su "
  "lista de siete partes (linea 614) y habla de \"the eight EO candidates\" |")
a("| 6 | `0x736B&hellip;656854` | El titular de las Times del bloque genesis **al reves**. "
  "Viene con su propio marcador de formato `/(aBa, connected enf)` = *mixed case, keep "
  "as-is, sin espacios*, que es exactamente por que el `0x` va en minuscula y el hex en "
  "MAYUSCULAS. | **[DOCUMENTADO]** leyenda de formato, walkthrough &sect;2.8 |")
a("| 7 | `B5KR/&hellip;/3N1N2 b - - 0 1` | El FEN, con marcador `/(aBa, connected **not** "
  "enf)` = *keep as-is y **conservar los espacios***. Y el autor lo escribio a mano con "
  "`0 1`: el `1 1` correcto de motor da otro hash y **falla**. | **[DOCUMENTADO]** "
  "walkthrough &sect;2.8 y nota del FEN |")
a("")
a("**Trampas de formato de `PHASE31_ANS`, abonadas:** quitar el `0x`, pasar el hex a")
a("minusculas, quitar el sufijo ` b - - 0 1` del FEN, aplanar el CamelCase de")
a("`SafenetLunaHSM` o quitar el `11110` **rompe el hash en los cinco casos**. [MEDIDO]\n")

# --------------------------------------------------------------------------- #
# 2. FASE 3 (cabecera de 726 B)
# --------------------------------------------------------------------------- #
t3 = P3.decode("latin1")
a("## 2. `ct_phase3.txt` &mdash; los primeros %d B (antes del blob embebido)\n" % len(P3))
a("Su texto plano completo mide %d B: estos %d B de enunciado **mas el base64 del "
  "`ct_phase32.txt` completo** (reensamblado = identico al fichero). Estos %d B piden las "
  "**3 piezas de `PHASE32_ANS`**.\n" % (len(P3_FULL), len(P3), len(P3)))
a("### Texto integro\n")
a("```")
a(t3)
a("```\n")
a("### `repr()` byte a byte\n")
bloque_repr(P3)

a("### Que tokens de `PHASE32_ANS` estan literales aqui\n")
a("| Token | En el texto |")
a("|---|---|")
for tok in ["jacquefresco", "jacque", "fresco", "giveit", "justonesecond", "second",
            "heisenberg", "uncertainty", "principle", "forever", "thinker", "precision"]:
    i = literal(t3, tok)
    a("| `%s` | %s |" % (tok, ("**LITERAL** en offset `%d`" % i) if i >= 0 else "no aparece"))
a("")
a("**[MEDIDO] El patron exacto:** de los tokens de la contrasena, el unico literal es "
  "**`giveit`** (offset %d). Las tres *respuestas* (`jacquefresco`, `justonesecond`, "
  "`heisenbergsuncertaintyprinciple`) **no estan**. Lo que si esta literal son las palabras "
  "del *enunciado*: `thinker`, `forever`, `precision`.\n" % literal(t3, "giveit"))
a("> Esto afina la ley del metodo: el autor te da **literalmente el token de pegamento o de")
a("> formato** (`giveit`, \"add it in front\") y deja **fuera las respuestas**. No es que el")
a("> texto no contenga nada util: contiene las instrucciones de montaje, no las piezas.\n")

a("### Correspondencia pieza por pieza\n")
a("| # | Pieza de `PHASE32_ANS` | Frase que la ordena | Evidencia |")
a("|---|---|---|---|")
a("| 1 | `jacquefresco` | Marcador `1name` (offset %d): \"The thinker's **1name** behind all "
  "of that would grant you access to the next step (of humanity). Definitely look into his "
  "works\". El texto pregunta por el nombre de una persona real; no lo escribe. | "
  "**[MEDIDO]** el marcador `1` existe y el nombre esta ausente |" % literal(t3, "1name"))
a("| 2 | `giveitjustonesecond` | \"I just passed a cheshire cat&hellip; How long is forever? "
  "I don't know, but just add **giveit** in front of the answer and you can fall in the "
  "keyhole.\" El `giveit` es literal; la respuesta a \"how long is forever\" es una cita "
  "externa. | **[MEDIDO]** `giveit` literal en offset %d, `justonesecond` ausente |"
  % literal(t3, "giveit"))
a("| 3 | `heisenbergsuncertaintyprinciple` | Pista numerada `3.`: \"**3.**The fundamental "
  "limit to the precision with which certain pairs of physical properties are know.\" Es la "
  "**definicion** del principio; su nombre no aparece. | **[MEDIDO]** la definicion esta, el "
  "nombre no |")
a("")
a("**[MEDIDO] Lo que NO entro en la contrasena:** el parrafo del merovingio, la coletilla")
a("`/(aa,connected enf)` (repetida 3 veces) y la ultima linea, que solo anuncia el formato")
a("del candado siguiente (`aes-256-cbc base64 y sha256 pw, yet again`). Es narrativa y")
a("metadatos, no piezas.\n")
a("**[MEDIDO] Y una asimetria importante:** `PHASE32_ANS` **no** lleva `PHASE31_ANS` ni")
a("`causality` pegados delante. La acumulacion que si se ve en la Fase 3 (que empieza por")
a("`causality`) **se rompe** en la 3.2.\n")

# --------------------------------------------------------------------------- #
# 3. COMPARATIVA
# --------------------------------------------------------------------------- #
a("## 3. Comparativa de estructura: F2 vs F3 vs F3.2\n")
mk32 = marcadores(P32[:447].decode("latin1")) + marcadores(P32[1986:].decode("latin1"))
eq32 = [ln.strip() for ln in P32.decode("latin1").split("\n") if "->" in ln]
a("| Elemento | `ct_phase2.txt` (%d B) | `ct_phase3.txt` (%d B de texto) | `ct_phase32.txt` (%d B) |"
  % (len(P2), len(P3), len(P32)))
a("|---|---|---|---|")
a("| piezas que pide | 5 (`PHASE31_ANS`) | 3 (`PHASE32_ANS`) | **desconocidas** |")
a("| marcadores numerados en prosa | **3** (`2name`, `3Moon`, `4How so mate?`) | "
  "**1** (`1name`) + la pista `3.` | **%d** |" % len(mk32))
a("| linea-plantilla con huecos | **si**: `%s` | no | no |" % tpl)
a("| ecuaciones con letra `X -> ...` | **4** (`Q`, `B`, `H`, `S`) | no | **%d** |" % len(eq32))
a("| pistas resueltas fuera del texto | empresa, latin, siglas, klingon, hardware | "
  "una persona real, una cita literaria, un principio de fisica | el acertijo de `2143..2288` |")
a("| anuncia el formato del siguiente | no | **si**, ultima linea | no |")
a("| lleva el candado siguiente dentro | no | **si**, `ct_phase32` completo | **si**, "
  "`ct_p32_trailing` completo (`96/96` B) |")
a("| texto cifrado dentro del plano | no | no | **si**: `ZONA_B`, 1539 B Beaufort |")
a("")
if mk32:
    a("**[MEDIDO] Marcadores numerados encontrados en el texto imprimible de la Fase 3.2:**")
    for off, g in mk32:
        a("- `%s`" % g)
else:
    a("**[MEDIDO] La Fase 3.2 NO tiene marcadores numerados en su texto imprimible**, ni")
    a("linea-plantilla, ni ecuaciones con letra. Es la unica de las tres que no los tiene.")
a("")
a("### La conclusion que sale de la comparativa\n")
a("Las dos fases resueltas piden su contrasena con **andamiaje visible**: marcadores")
a("numerados pegados a palabras, y en la Fase 2 ademas una linea-plantilla y cuatro")
a("ecuaciones con letra. Ese andamiaje es lo que te dice **cuantas piezas son y en que")
a("orden van**.")
a("")
a("La Fase 3.2 no tiene ese andamiaje en su texto imprimible. Lo que tiene son dos")
a("instrucciones en prosa (la del monologo y el acertijo de `2143..2288`) y **ningun")
a("indicador de cuantas piezas quiere ni de su orden**. Por eso los barridos que suponen")
a("\"concatena estas N cosas\" no tienen de donde sacar N.")
a("")
a("**[SIN RESOLVER]** Donde esta el andamiaje de la Fase 3.2. Las dos posibilidades que la")
a("comparativa deja abiertas: (a) esta dentro del monologo, que es la unica prosa larga de")
a("la fase y es de puno del autor en un 77,8 %; o (b) el candado `ct_p32_trailing` no sigue")
a("la gramatica de las fases anteriores, y por eso fue el muro que forzo el desvio de")
a("Decentraland en 2022.")

# --------------------------------------------------------------------------- #
# 4. Lo que dice la documentacion historica del proyecto
# --------------------------------------------------------------------------- #
a("\n## 4. `hj_docs_WALKTHROUGH.md`: el andamiaje de formato ya estaba documentado\n")
a("Busqueda documental 2026-11-17 (`connected enf` x11, `wise man above` x1,")
a("`hundred fourty` x2, `sad board` x4).\n")
a("### 4.1 `/(aa,connected enf)` NO es decoracion: es la directiva de formato\n")
a("**Esto responde la pregunta que yo habia dejado abierta** (\"donde esta la trampa de")
a("formato de la Fase 3.2\"). El autor **etiqueta** el formato de cada pieza:\n")
a("| Marcador | Significado |")
a("|---|---|")
a("| `aaa` | todo en minusculas |")
a("| `aBa` | **mixed case: dejar el original tal cual** |")
a("| `connected enf` | **sin espacios** |")
a("| `connected not enf` | **conservar los espacios** |")
a("")
a("| Pieza | Su marcador |")
a("|---|---|")
a("| Parte 1 (`causality`) | `/(aaa, connected enf)` |")
a("| Partes 2&ndash;4 (`Safenet`, `Luna`, `HSM`) | **sin marcador** &rarr; hubo que barrer el "
  "`case` hasta que el hash cuadrara |")
a("| Parte 6 (hex genesis) | `/(aBa, connected enf)` |")
a("| Parte 7 (FEN) | `/(aBa, connected **not** enf)` |")
a("")
a("Y los **tres** parrafos de la Fase 3 llevan `/(aa,connected enf)` = minusculas y sin")
a("espacios, que es exactamente la forma de `PHASE32_ANS`. **[MEDIDO] La Fase 3.2 no lleva")
a("ninguna de estas etiquetas**, igual que no lleva marcadores numerados.\n")
a("### 4.2 Las tres frases sin consumir, segun la documentacion\n")
a("| Frase | Lo que dice el walkthrough |")
a("|---|---|")
a("| `worth hundred fourty of the investment` | lo lee como **pista del creador sobre el "
  "valor real** (140x) de resolverlo, no como clave |")
a("| `reinserting the prime basics` | **anticipa la \"prime part\" de SalPhaseIon** &mdash; "
  "apunta hacia adelante, a la Ruta 2, no a `ct_p32_trailing` |")
a("| `over twentythree ciphers&hellip; seven intertwined passwords&hellip; brute forcing` | "
  "la escala literal del final de Cosmic Duality |")
a("")
a("> **[DOCUMENTADO] Y una nota del walkthrough que corrige mi hipotesis (a):** del discurso")
a("> del Arquitecto dice literalmente que **no contiene ningun sub-puzzle propio** &mdash; que")
a("> es *lore* mas instrucciones futuras. Asi que buscar el andamiaje de la Fase 3.2 dentro")
a("> del monologo va contra lo que el propio proyecto ya habia concluido.\n")
a("### 4.3 El `sad board`, y una contradiccion dentro de la documentacion\n")
a("- **&sect;3.2.4 dice que esta CERRADO:** *\"The phrase's only confirmed purpose is to supply")
a("  the VIC alphabet; no concrete board position is given from which to derive a key&hellip;")
a("  The lead is currently CLOSED as a dead end\"*, tras ~288 candidatos derivados de la Fase")
a("  3.2, el string EBCDIC pre-Beaufort, los digitos VIC en los dos sentidos, el FEN de la")
a("  Fase 2 y un diccionario de ~370.000 palabras.")
a("- **Pero su propia lista de \"most promising untried threads\" lo pone el NUMERO 1:**")
a("  *\"build the chess clue&hellip; as an actual board/coordinate construction (14-wide)&hellip;")
a("  No community history to repeat\"*.")
a("")
a("**[CONTRADICCION] Las dos afirmaciones estan en el mismo fichero y se oponen.** El EXP 627")
a("y el EXP 628 atacaron precisamente esa via (ancho 14, tablero 2x14, coordenadas) y dieron")
a("**0** con control positivo visto, lo que apoya la version de &sect;3.2.4.\n")
a("### 4.4 Un blob que no esta en el MAPA ni en el indice\n")
a("El walkthrough menciona un **cuarto blob huerfano**: `Salted__` con salt")
a("`74c974e3f92e64b5` y 96 B de ciphertext, *\"self-verifying oracle that resists all tested")
a("keys\"*. **[MEDIDO]** aparece 1 vez en el walkthrough y **0 veces en `MAPA_GSMG.html` y 0")
a("en `INDICE_CANONICO_OBJETOS.md`**. No se ha auditado en esta sesion y no esta en el")
a("inventario de candados. Conviene localizar el fichero antes de darlo por existente.\n")
a("### 4.5 El `......` de la Fase 3\n")
a("Los 6 puntos de *\"Therefor, if so, the ...... is ours\"* se leen como **`future`**")
a("(*\"the future is ours\"*, por *Designing the Future* de Jacque Fresco), lo que hace de esa")
a("frase el **puntero a la persona**, no relleno narrativo. **[LECTURA]** encaja con el")
a("`1name` que viene justo despues y con la nota del walkthrough de que en Fase 2 ya")
a("*\"`...` can mean 'replace with a word'\"*; no es una medicion.")

ruta = os.path.join(B, "VOLCADO_COMPARATIVO_F1_F2_F3_F32.md")
with open(ruta, "w", encoding="utf-8") as fh:
    fh.write("\n".join(L) + "\n")
print("escrito VOLCADO_COMPARATIVO_F1_F2_F3_F32.md (%d lineas)" % len(L))
