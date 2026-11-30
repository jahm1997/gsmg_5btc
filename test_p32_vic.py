vic_digits = "15165943121972409169171213758951813141543131412428154191312181219433121171617137149110916631213131281491109166131412199114371612126021664313711154112"
target = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Let's inspect the chess clue:
# "A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen."
# What are the straddles and what is the board layout?
print("len digits:", len(vic_digits))
print("len target:", len(target))

# In experimento_154_vic_straddle.py:
table = {
 '0':'F','2':'U','3':'B','5':'C','6':'D','7':'O','8':'R','9':'A',
 '10':'.','11':'L','12':'E','13':'T','14':'H','15':'I','16':'N','17':'G','18':'K','19':'Y',
 '40':'M','41':'V','42':'P','43':'S','44':'.','45':'J','46':'Q','47':'Z','48':'X','49':'W',
}

out = []
i = 0
straddles = ('1', '4')
while i < len(vic_digits):
    c = vic_digits[i]
    if c in straddles and i + 1 < len(vic_digits):
        pair = vic_digits[i:i+2]
        ch = table.get(pair, '?')
        out.append(ch)
        i += 2
    else:
        ch = table.get(c, '?')
        out.append(ch)
        i += 1

decoded = ''.join(out)
print("Decoded with table:", decoded)
print("Matches target?", decoded.replace('.', '') == target or decoded == target)

