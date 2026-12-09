import json, urllib.request

articles = json.load(open("data/articles.json", encoding="utf-8"))

def embed(texts):
    req = urllib.request.Request(
        "http://localhost:11434/api/embed",
        data=json.dumps({"model": "bge-m3", "input": texts}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    return json.load(urllib.request.urlopen(req, timeout=600))["embeddings"]

vectors = []
batch = 8
for i in range(0, len(articles), batch):
    chunk = articles[i:i + batch]
    vectors += embed([a["text"] for a in chunk])
    print(len(vectors), "از", len(articles))

for a, v in zip(articles, vectors):
    a["embedding"] = v

json.dump(articles, open("data/articles_embedded.json", "w", encoding="utf-8"), ensure_ascii=False)
print("تمام شد")
