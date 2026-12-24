from sentence_transformers import SentenceTransformer

# 임베딩 모델 불러오기
model = SentenceTransformer(
    "intfloat/multilingual-e5-small",
    device="cpu"
)

# 임베딩할 문장
text = "Docker는 컨테이너 기술입니다."

# 문장을 벡터로 변환
embedding = model.encode(
    "passage: " + text,
    normalize_embeddings=True
)

print("원본 문장:", text)
print("벡터 차원:", len(embedding))
print("벡터 자료형:", type(embedding))
print("앞부분 숫자 10개:", embedding[:10])