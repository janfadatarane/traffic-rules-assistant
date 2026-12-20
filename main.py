import os, json, time, urllib.request
import psycopg2
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

load_dotenv()
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = "qwen2.5:3b"
MIN_SCORE = 0.45
KEEP = "30m"
app = FastAPI(title="دستیار آیین‌نامه راهنمایی و رانندگی")

def post(path, payload):
    req = urllib.request.Request(
        OLLAMA_URL + path,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=900))

def embed(text):
    return post("/api/embed", {"model": "bge-m3", "input": text, "keep_alive": KEEP})["embeddings"][0]

def label(section, number):
    return ("آیین‌نامه" if section == 0 else "پیوست") + " ماده " + str(number)
ARTICLES = None

def search_json(vector, k=3):
    global ARTICLES
    if ARTICLES is None:
        with open("data/articles_embedded.json", encoding="utf-8") as f:
            ARTICLES = json.load(f)
    qn = sum(x * x for x in vector) ** 0.5
    scored = []
    for a in ARTICLES:
        e = a["embedding"]
        en = sum(x * x for x in e) ** 0.5
        dot = sum(x * y for x, y in zip(vector, e))
        scored.append((a["section"], a["number"], a["text"], dot / (qn * en)))
    scored.sort(key=lambda r: r[3], reverse=True)
    return scored[:k]

def search_db(vector, k=3):
    v = str(vector)
    conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=30)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT section, number, text, 1 - (embedding <=> %s::vector) AS score "
            "FROM articles ORDER BY embedding <=> %s::vector LIMIT %s",
            (v, v, k),
        )
        return cur.fetchall()
    finally:
        conn.close()
def search(vector, k=3):
    try:
        return search_db(vector, k)
    except Exception as e:
        print("DB failed, using JSON:", type(e).__name__)
        return search_json(vector, k)
class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(body: Question):
    t0 = time.time()
    qv = embed(body.question)
    t1 = time.time()
    rows = search(qv)
    t2 = time.time()
    best = float(rows[0][3])
    timings = {"embed": round(t1 - t0, 1), "db": round(t2 - t1, 1), "llm": 0.0}

    if best < MIN_SCORE:
        print("NO MATCH best=%.3f" % best, timings)
        return {"answer": "در آیین‌نامه مطلب مرتبطی با این سؤال پیدا نکردم.",
                "not_found": True, "sources": [], "best": round(best, 3), "timings": timings}

    context = "\n\n".join("[" + label(s, n) + "]\n" + t[:1500] for s, n, t, sc in rows)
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
        "keep_alive": KEEP,
        "options": {"temperature": 0.2, "num_ctx": 4096, "num_predict": 400},
    })
    timings["llm"] = round(time.time() - t2, 1)
    answer = resp["message"]["content"]
    print("best=%.3f" % best, timings)

    not_found = any(w in answer for w in ("نیافتم", "پیدا نکردم", "یافت نشد"))
    limit = 400 if not_found else 1500
    sources = [
        {"title": label(s, n), "text": t[:limit], "score": round(float(sc), 3)}
        for s, n, t, sc in rows
    ]
    return {"answer": answer, "not_found": not_found, "sources": sources,
            "best": round(best, 3), "timings": timings}

PAGE = """<!doctype html><meta charset="utf-8"><title>دستیار آیین‌نامه راهنمایی و رانندگی</title>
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
  return e;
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
  if (d.sources.length > 0) {
    add("h3", d.not_found ? "ماده‌های نزدیک به سؤال (پاسخ مستقیم سؤال نیستن)" : "منابع", out);
    d.sources.forEach(s => {
      add("h4", s.title + " (شباهت " + s.score + ")", out);
      add("p", s.text, out);
    });
  }
  const info = add("small", "بهترین شباهت: " + d.best + " | زمان (ثانیه): ساخت بردار " + d.timings.embed + "، دیتابیس " + d.timings.db + "، نوشتن جواب " + d.timings.llm, out);
  info.style.color = "gray";
}
</script>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE
