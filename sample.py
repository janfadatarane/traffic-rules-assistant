import json, random, html, webbrowser
from pathlib import Path

articles = [a for a in json.load(open("data/articles.json", encoding="utf-8"))
            if a["section"] == 0 and len(a["text"]) < 1500]
random.seed(7)
pick = sorted(random.sample(articles, 25), key=lambda a: a["number"])

parts = ['<meta charset="utf-8"><body dir="rtl" style="font-family:Tahoma;max-width:800px;margin:2em auto;line-height:1.9">']
parts.append("<h2>ماده‌های تصادفی برای نوشتن سؤال</h2>")
for a in pick:
    parts.append("<h3>ماده " + str(a["number"]) + "</h3><p>" + html.escape(a["text"][:600]).replace("\n", "<br>") + "</p>")
Path("sample.html").write_text("".join(parts), encoding="utf-8")
webbrowser.open(Path("sample.html").resolve().as_uri())
