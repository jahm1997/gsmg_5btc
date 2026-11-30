dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabea" # 91 chars
m91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

print(f"len dbbi: {len(dbbi)}, len m91: {len(m91)}")

diff_fwd = "".join(chr(ord('a') + (ord(dbbi[i]) - ord(m91[i])) % 26) for i in range(91))
diff_rev = "".join(chr(ord('a') + (ord(m91[i]) - ord(dbbi[i])) % 26) for i in range(91))
sum_mod = "".join(chr(ord('a') + (ord(dbbi[i]) - ord('a') + ord(m91[i]) - ord('a')) % 26) for i in range(91))

print("\n(dbbi - m91) mod 26:")
print(diff_fwd)
print("\n(m91 - dbbi) mod 26:")
print(diff_rev)
print("\n(dbbi + m91) mod 26:")
print(sum_mod)
