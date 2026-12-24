import json
from pathlib import Path
from sentence_transformers import SentenceTransformer


# 임베딩 모델 로딩
model = SentenceTransformer(
    "intfloat/multilingual-e5-small",
    device="cpu"
)


# 검색어 입력
query = input("검색어 입력: ").strip()

if not query:
    raise SystemExit("검색어를 입력해주세요.")


# 질문을 벡터로 변환
query_vector = model.encode(
    "query: " + query,
    normalize_embeddings=True
)


# Qdrant 검색 요청 데이터
request = {
    "query": query_vector.tolist(),
    "limit": 3,
    "with_payload": True,
    "with_vector": False,
    "params": {
        "exact": True
    }
}


# JSON 파일 저장
output_dir = Path(__file__).resolve().parents[2] / "data"
output_dir.mkdir(exist_ok=True)

with open(output_dir / "query.json", "w", encoding="utf-8") as f:
    json.dump(request, f, ensure_ascii=False, indent=2)


print("검색어:", query)
print("벡터 차원:", len(query_vector))
print("검색 요청 파일 생성 완료")