from qdrant_client import QdrantClient, models
from uuid import uuid5, NAMESPACE_URL
from main import prepare_search

# Qdrant 연결
client = QdrantClient(
    url="http://127.0.0.1:16333"
)

COLLECTION = "myrag_chunks"

# 기존 임베딩 함수 재사용
model, chunks, vectors = prepare_search()

if not chunks:
    raise SystemExit("저장할 청크가 없습니다.")

# 컬렉션 생성
if not client.collection_exists(COLLECTION):
    client.create_collection(
        collection_name=COLLECTION,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )

    print("컬렉션 생성 완료")

# 저장할 데이터 준비
points = []

for i, chunk in enumerate(chunks):

    point_id = str(uuid5(
        NAMESPACE_URL,
        f"{chunk['id']}:{chunk['start']}"
    ))

    point = models.PointStruct(
        id=point_id,
        vector=vectors[i].tolist(),
        payload=chunk
    )

    points.append(point)

# Qdrant에 저장
client.upsert(
    collection_name=COLLECTION,
    points=points,
    wait=True
)

print("벡터 저장 완료")

# 저장 개수 확인
result = client.count(
    collection_name=COLLECTION,
    exact=True
)

print("저장된 벡터 개수:", result.count)

client.close()