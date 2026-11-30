import re
from collections import Counter

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# All bigrams in dbbi
bigrams = [dbbi[i:i+2] for i in range(len(dbbi)-1)]
c = Counter(bigrams)
print("Top 10 bigrams in dbbi:")
for bg, cnt in c.most_common(10):
    print(f"  '{bg}': {cnt} times")

# Trigrams
trigrams = [dbbi[i:i+3] for i in range(len(dbbi)-2)]
c3 = Counter(trigrams)
print("\nTop 10 trigrams in dbbi:")
for tg, cnt in c3.most_common(10):
    print(f"  '{tg}': {cnt} times")

# Where does 'be' appear?
matches = [m.start() for m in re.finditer('be', dbbi)]
print(f"\nThe bigram 'be' appears {len(matches)} times at indices:", matches)

