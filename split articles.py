
import re, json
from pathlib import Path

text = Path("data/aeennameh.txt").read_text(encoding="utf-8")


digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
text = text.translate(digits)
pattern = re.compile(r"(?m)^\s*ماده\s*\(?\s*(\d+)\s*\)?")
matches = list(pattern.finditer(text))

articles = []
for i, m in enumerate(matches):
    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
    articles.append({"number": int(m.group(1)), "text": text[m.start():end].strip()})

print("تعداد ماده‌ها:", len(articles))
nums = [a["number"] for a in articles]
print("شماره‌های پیدا نشده:", sorted(set(range(1, max(nums) + 1)) - set(nums)))

Path("data/articles.json").write_text(
    json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8"
)