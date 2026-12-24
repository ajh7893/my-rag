# My RAG

공개 문서에서 근거를 찾아 답하는 RAG 서비스를 직접 만들며 기록한 실습 노트입니다. 단계마다 실행한 명령과 결과를 비교하고, 오류를 어떻게 찾아 고쳤는지 정리합니다.

**[학습 로드맵](ROADMAP.md)** · **[맥북에서 시작하기](examples/01-fastapi/README.md#macos)** · [전체 실행 가이드](examples/01-fastapi/README.md) · [예제 코드](examples/01-fastapi/main.py)

22강에서 Qwen3-8B로 512토큰을 생성했습니다. CPU에서 73.19초, RTX 4070에서 5.97초가 걸렸습니다. 다음 실습에서는 검색한 문단과 질문을 함께 모델에 전달합니다.

**[22강 측정 코드와 결과](docs/03-qwen-inference.md)** · [검색과 Qdrant 실습 노트](docs/02-search-qdrant.html) · [Docker Compose 예제](examples/03-compose)

## 01 · Docker로 배포한 첫 FastAPI

**2026.12.22** · Linux · Docker · SSH · Python 3.12 · FastAPI

PC에서 보낸 질문이 원격 컨테이너에 도착하기까지의 경로를 따라갔습니다. 같은 이미지로 만든 두 컨테이너에서 파일을 비교하고, SSH 터널을 통해 접속한 뒤, 질문을 JSON으로 받아 글자 수를 반환하는 API를 만들었습니다.

**[실습 노트 읽기](docs/01-docker-fastapi.md)** · [오프라인 HTML 파일](docs/01-docker-fastapi.html)

HTML 파일은 GitHub의 **Download raw file**로 내려받아 브라우저에서 열면 됩니다. 인터넷 연결 없이 예제 요청을 바꿔 보고, 오류 응답과 정상 응답을 비교할 수 있습니다.

| 직접 확인한 것 | 결과 |
| --- | --- |
| 같은 소스로 이미지를 두 번 빌드하면 어떻게 될까? | 두 태그가 같은 이미지 ID를 가리켰습니다. 소스를 바꾸고 빌드하자 ID가 달라졌습니다. |
| 컨테이너를 삭제해도 어떤 파일이 남을까? | 컨테이너 안에서만 만든 파일은 사라졌고, 호스트에서 연결한 파일은 남았습니다. |
| 질문을 보냈을 때 왜 500이 발생했을까? | 로그에서 필드명 오타를 찾아 수정하고 새 이미지를 실행했습니다. 같은 요청이 200으로 처리됐습니다. |

첫 예제의 `POST /ask`는 질문과 글자 수를 돌려줍니다. [검색 예제](examples/03-compose/main.py)의 `POST /semantic-search`는 Qdrant에서 관련 문단을 찾아 유사도 점수와 함께 반환합니다.

> 이 저장소의 명령은 개인 실습용 예시입니다. 접속 주소, 계정 정보, 운영 설정과 원본 데이터는 포함하지 않습니다.
