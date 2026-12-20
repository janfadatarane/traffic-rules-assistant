# Traffic Rules Q&A Assistant

A question-answering assistant for the Iranian traffic regulations (1384 edition), built as a bachelor's capstone project. It uses Retrieval-Augmented Generation (RAG): relevant articles are retrieved first, then a small language model writes an answer based only on those articles.

Persian version: [README.fa.md](README.fa.md)

## How it works

1. The user's question is converted to a vector with the `bge-m3` embedding model.
2. The vector is compared with the vectors of all 233 articles, and the 3 closest articles are selected.
3. The `qwen2.5:3b` model writes the answer using only those articles.
4. If the best similarity score is below 0.45, the app says it found nothing relevant.

## Tech stack

- Python, FastAPI
- Ollama (`bge-m3` for embeddings, `qwen2.5:3b` for answers)
- PostgreSQL on Neon with the pgvector extension
- Fallback: if the database connection fails, search runs automatically over `data/articles_embedded.json`

## Project structure

- `main.py`: API server and web page
- `split_articles.py`: splits the regulation text into articles
- `embed_all.py`: creates embeddings for all articles
- `load_to_db.py`: loads articles into the database
- `eval.py`, `tests.txt`: retrieval evaluation
- `diag.py`: shows the rank of an article for a given question
- `Dockerfile`: Docker image definition

## Prerequisites

- Install [Ollama](https://ollama.com) and pull the two models:

```
ollama pull bge-m3
ollama pull qwen2.5:3b
```

- Create a `.env` file in the project folder:

```
DATABASE_URL=your-database-connection-string
```

## Run locally (Windows)

```
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000 in your browser.

## Run with Docker

Docker Desktop and Ollama must be running.

```
docker build -t traffic-rules-assistant .
docker run --rm -p 8000:8000 --env-file .env -e OLLAMA_URL=http://host.docker.internal:11434 traffic-rules-assistant
```

Then open http://127.0.0.1:8000.

## Evaluation

On a retrieval test of 14 questions, the correct article was the top result 11 times and within the top 3 results 14 times. This is a small sample and gives only a rough picture.

## Limitations

- The regulation text (1384 edition) comes from an unofficial source and may be incomplete or missing later amendments.
- Fines are not part of this regulation, so the assistant cannot answer questions about fine amounts.
- The language model used is limited and sometimes gives incomplete or inaccurate answers. Always read the articles shown below each answer.
- This project is not legal advice.