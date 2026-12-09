import json, math, urllib.request
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

MODEL = "qwen2.5:3b"
articles = json.load(open("data/articles_embedded.json", encoding="utf-8"))
app = FastAPI(title="دستیار آیین‌نامه راهنمایی و رانندگی")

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

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question):
    q = embed(body.question)
    top = sorted(articles, key=lambda a: cos(q, a["embedding"]), reverse=True)[:3]
    context = "\n\n".join("[" + label(a) + "]\n" + a["text"][:1500] for a in top)
    prompt = (
        "تو دستیار آیین‌نامه راهنمایی و رانندگی هستی. فقط با استفاده از متن‌های زیر به سؤال پاسخ بده. "
        "اگر پاسخ در متن‌ها نیست، بگو «در متن‌های پیدا شده پاسخی نیافتم». "
        "پاسخ را کوتاه، به فارسی و با ذکر شماره ماده بنویس. هیچ چیز از خودت اضافه نکن.\n\n"
        "متن‌ها:\n" + context + "\n\nسؤال: " + body.question
    )
    resp = post("/api/chat", {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"temperature": 0.2, "num_ctx": 4096},
    })
    return {
        "answer": resp["message"]["content"],
        "sources": [{"title": label(a), "text": a["text"][:1500]} for a in top],
    }

PAGE = """<!doctype html><meta charset="utf-8">
<body dir="rtl" style="font-family:Tahoma;max-width:800px;margin:2em auto;line-height:1.9">
<h2>دستیار آیین‌نامه راهنمایی و رانندگی</h2>
<textarea id="q" rows="3" style="width:100%"></textarea><br>
<button onclick="ask()">بپرس</button>
<div id="out"></div>
<script>
function add(tag, text, parent) {
  const e = document.createElement(tag);
  e.textContent = text;
  e.style.whiteSpace = "pre-wrap";
  parent.appendChild(e);
}
async function ask() {
  const out = document.getElementById("out");
  out.textContent = "در حال پاسخ دادن...";
  const r = await fetch("/ask", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({question: document.getElementById("q").value}),
  });
  const d = await r.json();
  out.textContent = "";
  add("h3", "پاسخ", out);
  add("p", d.answer, out);
  add("h3", "منابع", out);
  d.sources.forEach(s => { add("h4", s.title, out); add("p", s.text, out); });
}
</script>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE
