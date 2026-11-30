text = (
    "IRHOWHHOINTORTEEWNRONIHOOSOMCXRHOWZIRHNVWNORPHERETREDNHUMIYIXURTURXHYRNMTHRSWHHWRITRNSNOTHUIRRING"
    "REKHHIVENWRHKHTEEHYVNHXOITOZYINBWUONXRWITDRBITEHNRHNTNHZBHTMCHNOHWIYXHOWIANAUUEWNSKNOWHINTHHDHILCTW"
    "VEITNCIOHEHOIORCNOTEBXFORHEREVENPOVIETANHNTANEPADGOYEEOIONENTRISTEREHRYYNRIHEQIWWNRSEEVTRPGFEEIOHWOQ"
    "PWWVROREDDTYNYOINOWRNNOHEANDITIIEWRHGTTHLTHAIOSOEFHHFHHNUOKREODSEHSZIIDMNTNHENHRTITHOTATITIOHOHHECS"
    "RRDXMHANEFOUTHEMNNREETATLTLONTRERGEIREAEB"
)

print(f"Longitud del texto descifrado: {len(text)} caracteres")

# Find occurrences of key terms
keywords = [
    "YIN", "YANG", "BIT", "HERE", "KNOW", "HINT", "EVEN", "NOTE", "FOR",
    "AND", "REVERSE", "LAST", "COMMAND", "PRIME", "RABBIT", "MATRIX", "THE"
]

print("\n--- Palabras clave encontradas en el texto ---")
for kw in keywords:
    pos = 0
    found = []
    while True:
        idx = text.find(kw, pos)
        if idx == -1: break
        found.append(idx)
        pos = idx + 1
    if found:
        print(f"'{kw}': encontrada en índice(s) {found}")
        for idx in found:
            start = max(0, idx - 15)
            end = min(len(text), idx + len(kw) + 15)
            print(f"   Contexto: ...{text[start:idx]} [{text[idx:idx+len(kw)]}] {text[idx+len(kw):end]}...")

# Word search in dictionary
WORDS_EN = ["THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD", "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "WHEN", "MAKE", "CAN", "LIKE", "TIME", "JUST", "KNOW", "TAKE", "INTO", "YEAR", "YOUR", "GOOD", "SOME", "COULD", "THEM", "SEE", "OTHER", "THAN", "THEN", "NOW", "LOOK", "ONLY", "COME", "ITS", "OVER", "THINK", "ALSO", "BACK", "AFTER", "USE", "TWO", "HOW", "OUR", "WORK", "FIRST", "WELL", "WAY", "EVEN", "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE", "DAY", "MOST", "US", "KNOW", "HINT", "NOTE", "HERE", "LAST", "BIT", "WRITE", "RING", "EVEN", "TREE", "CHOICE", "FREE", "REST"]

print("\n--- Otras palabras de diccionario detectadas ---")
found_words = []
for w in set(WORDS_EN):
    idx = text.find(w)
    if idx != -1:
        found_words.append((idx, w))

for idx, w in sorted(found_words):
    print(f"Pos {idx:03d} | '{w}'")

