import os, json, urllib.request
import psycopg2
from dotenv import load_dotenv

load_dotenv()

def embed(text):
    req = urllib.request.Request(
        "http://localhost:11434/api/embed",
        data=json.dumps({"model": "bge-m3", "input": text}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=300))["embeddings"][0]

raw = open("tests.txt", encoding="utf-8-sig").read().replace("\r\n", "\n").strip()
blocks = [b.strip().split("\n") for b in raw.split("\n\n")]
tests = [(b[0].strip(), int(b[1].strip())) for b in blocks if len(b) >= 2]

conn = psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=30)
cur = conn.cursor()
top1 = top3 = 0
for question, expected in tests:
    cur.execute(
        "SELECT number FROM articles WHERE section = 0 ORDER BY embedding <=> %s::vector LIMIT 3",
        (str(embed(question)),),
    )
    found = [r[0] for r in cur.fetchall()]
    in1 = found[:1] == [expected]
    in3 = expected in found
    top1 += in1
    top3 += in3
    print("OK  " if in3 else "MISS", "| expected", expected, "| found", found)

print("top1:", top1, "of", len(tests), "| top3:", top3, "of", len(tests))
conn.close()
