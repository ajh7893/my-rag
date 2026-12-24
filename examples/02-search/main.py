from fastapi import FastAPI, Depends, HTTPException
from sentence_transformers import SentenceTransformer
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
    documents = load_documents()
    chunks = make_chunks(documents)


    return {
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "chunks": chunks
    }



# AI 모델 및 문서 벡터 초기화
def prepare_search():
    print("임베딩 모델 로딩 시작")

    model = SentenceTransformer(
        "intfloat/multilingual-e5-small",
        device="cpu"
    )

    documents = load_documents()
    chunks = make_chunks(documents)

    texts = []

    for chunk in chunks:
        texts.append("passage: " + chunk["content"])

    chunk_vectors = None

    if texts:
        chunk_vectors = model.encode(
            texts,
            normalize_embeddings=True
        )

    print("임베딩 모델 로딩 완료")
    print("청크 개수:", len(chunks))

    return model, chunks, chunk_vectors

@app.post("/semantic-search")
def semantic_search(
    body: Question,
    index=Depends(prepare_search, scope="lifespan")
):
    model, chunks, chunk_vectors = index

    query = body.question.strip()

    if not query:
        raise HTTPException(
            status_code=422,
            detail="검색어를 입력해주세요."
        )

    if not chunks:
        return {
            "query": query,
            "count": 0,
            "results": []
        }

    # 질문 임베딩
    query_vector = model.encode(
        "query: " + query,
        normalize_embeddings=True
    )

    # 코사인 유사도 계산
    scores = chunk_vectors @ query_vector

    # 상위 3개 검색
    top_indices = scores.argsort()[::-1][:3]

    results = []

    for i in top_indices:
        results.append({
            "id": chunks[i]["id"],
            "title": chunks[i]["title"],
            "content": chunks[i]["content"],
            "start": chunks[i]["start"],
            "score": round(float(scores[i]), 4)
        })

    return {
        "query": query,
        "count": len(results),
        "results": results
    }