import re, json
from pathlib import Path

text = Path("data/aeennameh.txt").read_text(encoding="utf-8")
digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
text = text.translate(digits)

# شروع هر ماده: «ماده <عدد> -» (حتی اگه وسط خط باشه)
pattern = re.compile(r"ماده\s*\(?\s*(\d+)\s*\)?\s*[-ـ–—]")
matches = list(pattern.finditer(text))

articles = []
section = 0
prev = 0
for i, m in enumerate(matches):
    num = int(m.group(1))
    if num == 1 and prev > 1:   # شماره دوباره از ۱ شروع شد = بخش جدید (مثلاً پیوست)
        section += 1
    prev = num
    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
    articles.append({"section": section, "number": num, "text": text[m.start():end].strip()})

print("کل ماده‌ها:", len(articles))
for s in sorted({a["section"] for a in articles}):
    group = [a for a in articles if a["section"] == s]
    nums = [a["number"] for a in group]
    missing = sorted(set(range(1, max(nums) + 1)) - set(nums))
    print(f"بخش {s}: {len(group)} ماده | بزرگ‌ترین شماره {max(nums)} | پیدا نشده: {missing}")
    print("   شروع:", group[0]["text"][:80].replace("\n", " "))

Path("data/articles.json").write_text(
    json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8"
)
