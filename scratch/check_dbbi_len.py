with open('sopa_salphaseion_cruda.txt', 'r') as f:
    soup = f.read()

# In soup:
# dbbi... then abbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa (104 bits bacon)
# Let's find the bacon chunk:
bacon1 = "abbababbaaaababbbabaaabbbaabaabbabaababbbbaaaabbbaabbabbbabababbabbababbabbaaabbabaababbbaabbabbbabaa"
idx = soup.find(bacon1)
dbbi_raw = soup[:idx].strip()
print("Length of dbbi_raw in soup:", len(dbbi_raw))
print("dbbi_raw:", dbbi_raw)

# Why did walkthrough say 91?
# Let's search walkthrough for dbbi length 91 or 94
