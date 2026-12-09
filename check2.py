import json, re
from pathlib import Path

a = json.load(open("data/articles.json", encoding="utf-8"))

print("=== ماده ۱ (هر تکه) ===")
for x in a:
    if x["number"] == 1:
        print(len(x["text"]), "کاراکتر |", x["text"][:150].replace("\n", " "))
        print("..")

text = Path("data/aeennameh.txt").read_text(encoding="utf-8")
digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
text = text.translate(digits)

print("=== اطراف 119 در متن ===")
for m in re.finditer(r"119", text):
    s = max(0, m.start() - 60)
    print(repr(text[s:m.end() + 80]))
    print("--")
