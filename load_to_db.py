import os, json
import psycopg2
from dotenv import load_dotenv

load_dotenv()
articles = json.load(open("data/articles_embedded.json", encoding="utf-8"))

conn = psycopg2.connect(os.environ["DATABASE_URL"])
cur = conn.cursor()

cur.execute("TRUNCATE articles RESTART IDENTITY")
for a in articles:
    cur.execute(
        "INSERT INTO articles (section, number, text, embedding) VALUES (%s, %s, %s, %s::vector)",
        (a["section"], a["number"], a["text"], str(a["embedding"])),
    )
conn.commit()

cur.execute("SELECT COUNT(*) FROM articles")
print("تعداد ردیف‌ها در دیتابیس:", cur.fetchone()[0])
conn.close()
