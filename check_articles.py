import json
from collections import Counter

a = json.load(open("data/articles.json", encoding="utf-8"))
nums = [x["number"] for x in a]
c = Counter(nums)
print("کل تکه‌ها:", len(nums), "| شماره‌های یکتا:", len(c))
print("شماره‌های تکراری:", [n for n, k in c.items() if k > 1])
for n in (118, 120):
    for x in a:
        if x["number"] == n:
            print("---", n, "---")
            print(x["text"][:200])
            break
