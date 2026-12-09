import json, math, urllib.request, html, webbrowser
from pathlib import Path

MODEL = "qwen2.5:3b"
articles = json.load(open("data/articles_embedded.json", encoding="utf-8"))

def post(path, payload):
    req = urllib.request.Request(
        "http://localhost:11434" + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=900))

def embed(text):
    return post("/api/embed", {"model": "bge-m3", "input": text})["embeddings"][0]

def cos(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)

def label(a):
    return ("آیین‌نامه" if a["section"] == 0 else "پیوست") + " ماده " + str(a["number"])

question = Path("question.txt").read_text(encoding="utf-8").strip()
q = embed(question)
top = sorted(articles, key=lambda a: cos(q, a["embedding"]), reverse=True)[:3]

context = "\n\n".join("[" + label(a) + "]\n" + a["text"][:1500] for a in top)

prompt = (
    "تو دستیار آیین‌نامه راهنمایی و رانندگی هستی. فقط با استفاده از متن‌های زیر به سؤال پاسخ بده. "
    "اگر پاسخ در متن‌ها نیست، بگو «در متن‌های پیدا شده پاسخی نیافتم». "
    "پاسخ را کوتاه، به فارسی و با ذکر شماره ماده بنویس. هیچ چیز از خودت اضافه نکن.\n\n"
    "متن‌ها:\n" + context + "\n\nسؤال: " + question
)

resp = post("/api/chat", {
    "model": MODEL,
    "messages": [{"role": "user", "content": prompt}],
    "stream": False,
    "options": {"temperature": 0.2, "num_ctx": 4096},
})
answer = resp["message"]["content"]

parts = ['<meta charset="utf-8"><body dir="rtl" style="font-family:Tahoma;max-width:800px;margin:2em auto;line-height:1.9">']
parts.append("<h2>سؤال: " + html.escape(question) + "</h2>")
parts.append("<h3>پاسخ</h3><p>" + html.escape(answer).replace("\n", "<br>") + "</p>")
parts.append("<hr><h3>منابعی که به مدل داده شد</h3>")
for a in top:
    parts.append("<h4>" + label(a) + "</h4><p>" + html.escape(a["text"][:1500]).replace("\n", "<br>") + "</p>")

Path("result.html").write_text("".join(parts), encoding="utf-8")
webbrowser.open(Path("result.html").resolve().as_uri())
