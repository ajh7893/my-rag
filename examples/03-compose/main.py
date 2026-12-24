import os

import torch
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from qdrant_client import QdrantClient, models
from qdrant_client.http.exceptions import ApiException
from sentence_transformers import SentenceTransformer

app = FastAPI(title="My RAG API")

QDRANT_URL = os.environ["QDRANT_URL"]
COLLECTION = "myrag_chunks"
MODEL_NAME = "intfloat/multilingual-e5-small"


class Question(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    question: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "qdrant_url": QDRANT_URL,
        "torch_version": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
    }


# 서버가 시작될 때 한 번 준비하고 종료될 때 연결을 정리한다.
def prepare_search():
    model = SentenceTransformer(MODEL_NAME, device="cpu")
    client = QdrantClient(url=QDRANT_URL, timeout=10)
    try:
        yield model, client
    finally:
        client.close()


@app.post("/semantic-search")
def semantic_search(
    body: Question,
    resources=Depends(prepare_search, scope="lifespan"),
):
    model, client = resources

    # 문서 벡터는 이미 저장되어 있으므로 질문만 임베딩한다.
    query_vector = model.encode(
        "query: " + body.question,
        normalize_embeddings=True,
    )

    try:
        response = client.query_points(
            collection_name=COLLECTION,
            query=query_vector.tolist(),
            limit=3,
            search_params=models.SearchParams(exact=True),
            with_payload=True,
            with_vectors=False,
        )
    except ApiException as exc:
        raise HTTPException(
            status_code=503,
            detail="Qdrant 검색에 실패했습니다. 서비스와 컬렉션을 확인하세요.",
        ) from exc

    results = []
    for point in response.points:
        payload = point.payload or {}
        results.append({
            "id": payload.get("id"),
            "title": payload.get("title"),
            "content": payload.get("content"),
            "start": payload.get("start"),
            "score": round(point.score, 4),
        })

    return {
        "query": body.question,
        "count": len(results),
        "results": results,
    }
