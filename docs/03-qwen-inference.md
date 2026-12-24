# 22강 · Qwen3-8B의 CPU와 GPU 생성 속도 비교

같은 질문에 대해 512토큰을 생성하는 데 CPU에서는 **73.19초**, RTX 4070에서는 **5.97초**가 걸렸다. llama.cpp가 보고한 초당 생성 토큰 수(TPS)를 기준으로 GPU 환경이 **12.27배** 빨랐다.

| 실행 환경 | 생성 토큰 수 | 생성 시간 | 생성 속도 |
| --- | ---: | ---: | ---: |
| CPU | 512 | 73.19초 | 6.98 TPS |
| NVIDIA GeForce RTX 4070 | 512 | 5.97초 | 85.63 TPS |

## 측정 조건

기존 CPU 서버가 사용하던 `Qwen3-8B-Q4_K_M.gguf`를 선택했다. GPU 컨테이너에 같은 모델 볼륨을 읽기 전용으로 연결해 두 환경에서 동일한 가중치를 사용했다.

- GPU 서버는 `-ngl 99 -c 8192 -np 1`로 실행했다. 모델을 불러온 뒤 `nvidia-smi`에서 `llama-server` 프로세스가 GPU 메모리 5,952 MiB를 점유한 것을 확인했다.
- 두 요청 모두 아래 질문과 생성 설정을 사용했다. 질문에 검색 결과를 추가하지 않았다.
- 각 환경에서 한 번씩 측정했다. 두 컨테이너의 llama.cpp 빌드가 달라서 하드웨어만 바꿨을 때의 효과를 분리하기는 어렵다.

## 측정 코드

실습에 쓴 요청을 Python 예제로 정리했다. 모델 경로는 환경마다 다르므로 예제에서는 `/v1/models`로 모델 ID를 조회한다. CPU와 GPU 서버에 각각 같은 모델 하나를 올린 뒤 아래 코드를 한 번씩 실행한다.

예제의 `127.0.0.1`은 llama.cpp가 실행 중인 환경을 가리킨다. 실습에서는 임시 Python 컨테이너에 `--network container:<서버 컨테이너 이름>`을 지정해 서버와 네트워크를 공유했다.

```python
import json
import urllib.request

base_url = "http://127.0.0.1:8080/v1"
with urllib.request.urlopen(f"{base_url}/models", timeout=10) as response:
    model_id = json.load(response)["data"][0]["id"]

question = "Docker의 개념과 장점, 단점, 실무 활용 사례를 한국어로 자세히 설명해줘. /no_think"
data = {
    "model": model_id,
    "messages": [{"role": "user", "content": question}],
    "temperature": 0.3,
    "max_tokens": 512,
    "stream": False,
}
request = urllib.request.Request(
    f"{base_url}/chat/completions",
    data=json.dumps(data).encode("utf-8"),
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(request, timeout=180) as response:
    timings = json.load(response)["timings"]

print(f"생성 토큰 수 {timings['predicted_n']}")
print(f"생성 시간 {timings['predicted_ms'] / 1000:.2f}초")
print(f"생성 속도 {timings['predicted_per_second']:.2f} TPS")
```

생성 속도 배수는 GPU의 `predicted_per_second`를 CPU의 같은 값으로 나눠 구했다. 생성 시간에는 모델 로딩, 문서 검색, 입력 처리, 네트워크 왕복 시간이 포함되지 않는다. 이후 RAG 응답 시간을 측정할 때는 질문을 보낸 시점부터 답변 전체를 받은 시점까지 따로 잰다.
