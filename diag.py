import os, json, urllib.request
import psycopg2
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
TARGET = 24

def embed(text):
    req = urllib.request.Request(
        "http://localhost:11434/api/embed",
        data=json.dumps({"model": "bge-m3", "input": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=300))["embeddings"][0]

question = Path("question.txt").read_text(encoding="utf-8-sig").strip()
v = str(embed(question))
conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=30)
cur = conn.cursor()
cur.execute(
    "SELECT number, length(text), 1 - (embedding <=> %s::vector) FROM articles "
    "WHERE section = 0 ORDER BY embedding <=> %s::vector", (v, v))
for rank, (n, ln, sc) in enumerate(cur.fetchall(), 1):
    if rank <= 10 or n == TARGET:
        print(rank, "| article", n, "| chars", ln, "| score", round(float(sc), 3),
              "<== TARGET" if n == TARGET else "")
conn.close()
