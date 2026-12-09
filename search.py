import json, math, urllib.request, html, webbrowser
from pathlib import Path

articles = json.load(open("data/articles_embedded.json", encoding="utf-8"))

def embed(text):
    req = urllib.request.Request(
        "http://localhost:11434/api/embed",
        data=json.dumps({"model": "bge-m3", "input": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req))["embeddings"][0]

def cos(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)

question = Path("question.txt").read_text(encoding="utf-8").strip()
q = embed(question)
scored = sorted(articles, key=lambda a: cos(q, a["embedding"]), reverse=True)

parts = ['<meta charset="utf-8"><body dir="rtl" style="font-family:Tahoma;max-width:800px;margin:2em auto;line-height:1.9">']
parts.append("<h2>سؤال: " + html.escape(question) + "</h2>")
for a in scored[:5]:
    label = "آیین‌نامه" if a["section"] == 0 else "پیوست"
    score = round(cos(q, a["embedding"]), 3)
    parts.append("<h3>" + label + " ماده " + str(a["number"]) + " (شباهت " + str(score) + ")</h3>")
    parts.append("<p>" + html.escape(a["text"][:1500]).replace("\n", "<br>") + "</p>")

Path("result.html").write_text("".join(parts), encoding="utf-8")
webbrowser.open(Path("result.html").resolve().as_uri())
