from fastapi import FastAPI
from pydantic import BaseModel, Field
from pathlib import Path

app = FastAPI(title="My RAG API")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


# 문서 폴더 경로
DOCS_DIR = Path(__file__).parent / "sample_docs"


# 문서 파일 불러오기
def load_documents():
    documents = []

    for file in sorted(DOCS_DIR.glob("*.txt")):
        content = file.read_text(encoding="utf-8-sig")

        documents.append({
            "id": file.name,
            "title": file.stem,
            "content": content.strip()
        })

    return documents


# 키워드 검색
def search(query, documents):
    results = []

    for doc in documents:
        if query.lower() in doc["content"].lower():
            results.append(doc)

    return results


# 서버 상태 확인
@app.get("/health")
def health():
    return {"status": "ok"}


# 질문 API
@app.post("/ask")
def ask(body: Question):
    return {
        "question": body.question,
        "length": len(body.question)
    }


# 문서 목록 조회 API
@app.get("/documents")
def get_documents():
    documents = load_documents()

    return {
        "count": len(documents),
        "documents": documents
    }


# 문서 검색 API
@app.post("/search")
def search_documents(body: Question):
    documents = load_documents()
    chunks = make_chunks(documents)
    results = search(body.question, chunks)

    return {
        "query": body.question,
        "count": len(results),
        "results": results
    }


def make_chunks(documents):
    chunks = []
    chunk_size =30
    overlab = 8

    for doc in documents:
        text = doc["content"]

        for start in range(0, len(text), chunk_size - overlab):
            end = start + chunk_size
            chunks. append({
                "id": doc["id"],
                "title": doc["title"],
                "start": start,
                "content": text[start:end]
            })

            if end >= len(text):
                break
    return chunks

@app.get("/chunks")
def get_chunks():
    document = load_documents()
    chunks = make_chunks(documents)


    return {
        "document_count": len(document),
        "chunk_count": len(chunks),
        "chunks": chunks
    }