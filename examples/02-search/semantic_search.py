from sentence_transformers import SentenceTransformer
from main import load_documents, make_chunks, search

# 임베딩 모델 로딩
model = SentenceTransformer(
    "intfloat/multilingual-e5-small",
    device="cpu"
)

# 기존 문서 로딩 및 청킹 함수 재사용
documents = load_documents()
chunks = make_chunks(documents)

# 청크에서 본문 추출
texts = []
for chunk in chunks:
    texts.append("passage: " + chunk["content"])


# 모든 청크를 벡터로 변환
chunk_vectors = model.encode(
    texts,
    normalize_embeddings=True
)

print("문서 개수:", len(documents))
print("청크 개수:", len(chunks))
print("벡터 크기:", chunk_vectors.shape)

# 검색어 입력
while True:
    query = input("\n검색어 입력 (종료: exit): ").strip()

    if query == "exit":
        break

    if not query:
        continue

    # 기존 키워드 검색
    keyword_results = search(query, chunks)
    print("키워드 검색 결과:", len(keyword_results), "개")

    # 질문을 벡터로 변환
    query_vector = model.encode(
        "query: " + query,
        normalize_embeddings=True
    )

    # 코사인 유사도 계산
    scores = chunk_vectors @ query_vector

    # 유사도가 높은 상위 3개 추출
    top_indices = scores.argsort()[::-1][:3]

    print("\n===== 의미 기반 검색 결과 =====")

    for i in top_indices:
        print("파일명:", chunks[i]["id"])
        print("유사도:", round(float(scores[i]), 4))
        print("내용:", chunks[i]["content"])
        print("-" * 40)