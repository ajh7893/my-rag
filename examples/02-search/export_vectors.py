import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from main import prepare_search

# 기존 임베딩 함수 재사용
model, chunks, vectors = prepare_search()

if not chunks:
    raise SystemExit("저장할 청크가 없습니다.")

# 저장 경로 생성
output_dir = Path(__file__).resolve().parents[2] / "data"
output_dir.mkdir(exist_ok=True)

points = []

for i, chunk in enumerate(chunks):

    point_id = str(uuid5(
        NAMESPACE_URL,
        f"{chunk['id']}:{chunk['start']}"
    ))

    points.append({
        "id": point_id,
        "vector": vectors[i].tolist(),
        "payload": chunk
    })

# JSON 파일 저장
with open(output_dir / "points.json", "w", encoding="utf-8") as f:
    json.dump(
        {"points": points},
        f,
        ensure_ascii=False,
        indent=2
    )

print("저장 완료:", len(points), "개")