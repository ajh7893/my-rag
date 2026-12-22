# 집에서 FastAPI 실습 이어가기

이 폴더는 [첫 실습 노트](../../docs/01-docker-fastapi.md)의 7장에 있는 세 파일을 그대로 옮긴 예제다. **집 PC에서 질문을 보내고 200과 422의 차이를 확인**하는 것이 목표다. 별도의 GPU, LLM, Docker, 원격 서버 계정이 없어도 된다.

| 필요한 것 | 용도 |
| --- | --- |
| Git | 공개 저장소 내려받기. Git이 없으면 [ZIP 파일](https://github.com/ajh7893/my-rag/archive/refs/heads/main.zip)을 받아 압축을 풀어도 된다. |
| Python 3.12 | 실습 때와 같은 버전으로 개인 PC에서 실행하기 |
| 인터넷 | 저장소와 패키지 내려받기, Swagger UI의 외부 리소스 불러오기 |

**복습만 하려면** [HTML 노트](../../docs/01-docker-fastapi.html)를 내려받아 브라우저에서 연다. 설치 없이 세 가지 응답을 모의 실험할 수 있다. 아래 단계는 실제 Python 서버를 실행하는 방법이다.

## 1. Windows PowerShell에서 처음 실행하기

[Git](https://git-scm.com/downloads)과 [Python](https://www.python.org/downloads/)이 있는지 확인한다. 아래에서는 Python 3.12와 Windows용 `py` 명령을 사용한다.

```powershell
git --version
py -3.12 --version
```

`my-rag`가 없는 상위 폴더에서 한 줄씩 실행한다. 이미 내려받았다면 2번으로 이동한다. ZIP을 풀었다면 `README.md`와 `ROADMAP.md`가 보이는 폴더에서 가상환경 생성부터 시작한다.

```powershell
git clone https://github.com/ajh7893/my-rag.git
cd my-rag
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r examples/01-fastapi/requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

- `git clone`은 공개된 파일과 Git 이력을 가져온다. 다른 PC의 가상환경이나 실행 중인 컨테이너는 옮겨지지 않는다.
- `venv`는 이 PC 전용 실행 환경을 만든다. 그 안의 Python을 직접 호출하므로 별도의 활성화 명령이나 PowerShell 정책 변경은 필요 없다.
- `--app-dir`은 `main.py`가 있는 위치를 알려 준다. `main:app`은 그 안의 FastAPI 객체다.
- `127.0.0.1`은 지금 명령을 실행한 내 PC다. 이 실습에서는 원격 접속이나 SSH 터널을 열지 않는다.

`Uvicorn running on http://127.0.0.1:8000`이 보이면 터미널을 열어 둔 채 3번을 진행한다. 종료할 때는 그 창에서 `Ctrl+C`를 누른다.

## 2. 다음 날 다시 실행하기

저장소 최상위 폴더에서 시작한다. `git status`에 작업 중인 파일이 있다면 먼저 작업을 정리한다. 아래 예시는 로컬에 미완료 변경이 없는 경우다.

```powershell
git status
git pull --ff-only
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

기존에 노트만 받았고 `.venv`가 없다면 `git pull --ff-only` 이후 1번의 가상환경 생성과 패키지 설치를 먼저 진행한다. 의존성 파일이 변경됐다면 설치 명령을 다시 실행한다.

## 3. 응답 확인하기

1. [상태 확인](http://127.0.0.1:8000/health)에서 `{"status":"ok"}`를 확인한다.
2. [Swagger UI](http://127.0.0.1:8000/docs)에서 **POST /ask → Try it out**을 선택한다.
3. 아래 두 요청을 한 번씩 입력하고 **Execute**를 누른다. 서버 터미널에서도 상태 코드를 확인한다.

| 요청 본문 | 기대 결과 |
| --- | --- |
| `{"question":"RAG란?"}` | 200 · `{"question":"RAG란?","length":5}` |
| `{"question":""}` | 422 · 최소 길이 검증 오류 |

브라우저에서 Swagger UI가 열리지 않으면 서버를 켜 둔 채 **두 번째 PowerShell 창**에서 다음 요청을 보낸다.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$body = [Text.Encoding]::UTF8.GetBytes('{"question":"RAG란?"}')
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -ContentType 'application/json; charset=utf-8' -Body $body
```

| 증상 | 확인할 것 |
| --- | --- |
| `py`를 찾을 수 없음 | `python --version`이 3.12라면 `python -m venv .venv`로 시작할 수 있다. |
| `No module named uvicorn` | 설치와 실행에 모두 같은 `.venv`의 Python을 썼는지 확인한다. |
| `Could not import module "main"` | 현재 위치가 저장소 최상위인지, `examples/01-fastapi/main.py`가 있는지 확인한다. |
| `8000` 포트 사용 중 | 다른 프로그램은 그대로 두고 `--port 8001`로 실행한다. 브라우저와 테스트 명령에도 같은 포트를 쓴다. |
| 원격 서버에서는 됐는데 집에서는 접속 실패 | 집에서 직접 실행한 주소는 `127.0.0.1:8000`이다. 첫 실습의 터널 주소와 다르다. |

## macOS와 Linux에서 실행하기

Python 3.12와 Git이 설치된 경우의 예시다. 새로 내려받을 때는 처음 두 줄부터, 이미 저장소 안에 있다면 세 번째 줄부터 실행한다.

```bash
git clone https://github.com/ajh7893/my-rag.git
cd my-rag
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/01-fastapi/requirements.txt
.venv/bin/python -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

## PC를 바꿔 가며 공부할 때

- 새 PC에서는 저장소를 한 번만 복제하고 가상환경을 새로 만든다. 작업을 시작할 때 `git status`와 `git pull --ff-only`로 현재 상태를 확인한다.
- 수정한 내용을 다른 PC에서 보려면 공개 가능한 파일만 골라 커밋하고 GitHub에 푸시해야 한다. 문서, 코드, 설정을 무조건 한꺼번에 추가하지 않는다.
- 이 폴더의 `Dockerfile`은 [Linux 서버 실습](../../docs/01-docker-fastapi.md)에서 사용한 루프백 8080 설정이다. 위의 집 PC 실행 절차에서는 Dockerfile을 사용하지 않는다.

**다음 과제** · [로드맵의 15강 연습 데이터](../../ROADMAP.md#15강-연습-데이터)를 이용해 키워드를 검색하는 함수를 직접 작성한다. 예제 폴더는 비교용으로 남겨 둔다.

참고 자료 · [Git clone](https://git-scm.com/docs/git-clone) · [Python 가상환경](https://docs.python.org/3.12/library/venv.html) · [Uvicorn 실행 설정](https://uvicorn.dev/settings/) · [FastAPI 대화형 문서](https://fastapi.tiangolo.com/tutorial/first-steps/)
