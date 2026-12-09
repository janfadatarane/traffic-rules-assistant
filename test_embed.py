import json, urllib.request

articles = json.load(open("data/articles.json", encoding="utf-8"))
sample = articles[117]["text"]
print(sample[:80])

req = urllib.request.Request(
    "http://localhost:11434/api/embed",
    data=json.dumps({"model": "bge-m3", "input": sample}).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
vec = json.load(urllib.request.urlopen(req))["embeddings"][0]
print("طول بردار:", len(vec))
print("چند عدد اول:", vec[:5])
