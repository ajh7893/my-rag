# 집에서 FastAPI 실습 이어가기

[맥북 · macOS](#macos) · [Windows](#windows) · [Linux](#linux) · [응답 확인](#응답-확인하기)

이 폴더는 [첫 실습 노트](../../docs/01-docker-fastapi.md)의 7장에 있는 세 파일을 그대로 옮긴 예제다. **집 PC에서 질문을 보내고 200과 422의 차이를 확인**하는 것이 목표다. 별도의 GPU, LLM, Docker, 원격 서버 계정이 없어도 된다.

| 필요한 것 | 용도 |
| --- | --- |
| Git | 공개 저장소 내려받기. Git이 없으면 [ZIP 파일](https://github.com/ajh7893/my-rag/archive/refs/heads/main.zip)을 받아 압축을 풀어도 된다. |
| Python 3.12 | 실습 때와 같은 버전으로 개인 PC에서 실행하기 |
| 인터넷 | 저장소와 패키지 내려받기, Swagger UI의 외부 리소스 불러오기 |

**복습만 하려면** [HTML 노트](../../docs/01-docker-fastapi.html)를 내려받아 브라우저에서 연다. 설치 없이 세 가지 응답을 모의 실험할 수 있다. 아래 단계는 실제 Python 서버를 실행하는 방법이다.

## macOS

**맥북에서는 터미널 창 하나와 브라우저만 있으면 된다.** 아래 명령은 Apple Silicon과 Intel 맥에서 같다. 이번 예제는 맥북 안에서 실행하므로 회사 네트워크, SSH 터널, Docker Desktop이 필요 없다.

### 1. Git과 Python 확인

`Command(⌘) + Space`로 Spotlight를 열고 **터미널**을 검색해 실행한다. 아래 명령을 한 줄씩 입력한다.

```zsh
git --version
python3.12 --version
```

- Git 버전이 나오면 그대로 진행한다. 개발자 도구 설치 창이 뜨면 설치 후 다시 확인한다. 필요하면 `xcode-select --install`로 [Apple 명령줄 도구](https://git-scm.com/install/mac)를 설치하거나 위의 ZIP 파일을 이용한다.
- `Python 3.12.x`가 표시되면 바로 2단계로 간다.
- `python3.12`를 찾지 못하고 Homebrew가 설치되어 있다면 `brew install python@3.12`를 실행한다. 설치 후 `python3.12 --version`을 다시 확인한다. [Homebrew 패키지 안내](https://formulae.brew.sh/formula/python@3.12)
- Homebrew 없이 시작하려면 `python3 --version`을 확인한다. 이미 Python 3.14를 쓰고 있다면 그대로 사용할 수 있다. 새로 설치할 때는 [Python 공식 macOS 설치 파일](https://www.python.org/downloads/macos/)에서 일반 3.14용 설치 프로그램을 선택하고 [인증서 설치 안내](https://docs.python.org/3/using/mac.html)에 따라 설치를 마친다. 새 터미널에서 `python3.14 --version`을 확인한 후 아래 가상환경 생성 줄만 `python3.14 -m venv .venv`로 바꾼다.

### 2. 저장소를 처음 내려받을 때

`~`는 내 맥의 홈 폴더다. 처음 복제하면 `~/my-rag`가 생긴다. 이미 복제한 폴더가 있다면 아래 명령 대신 그 폴더로 이동한다. ZIP을 받았다면 압축을 풀고 `README.md`와 `ROADMAP.md`가 보이는 폴더를 터미널에서 연다.

```zsh
cd ~
git clone https://github.com/ajh7893/my-rag.git
cd my-rag
```

### 3. 맥 전용 가상환경 생성과 첫 실행

```zsh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r examples/01-fastapi/requirements.txt
.venv/bin/python -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

`.venv/bin/python`은 방금 만든 맥용 가상환경의 Python이다. 이 경로를 직접 쓰면 가상환경을 별도로 활성화할 필요가 없다. Windows에서 만든 `.venv`는 가져오지 않는다.

`Uvicorn running on http://127.0.0.1:8000`이 나오면 터미널을 그대로 두고 [상태 확인](http://127.0.0.1:8000/health)과 [Swagger UI](http://127.0.0.1:8000/docs)를 연다. [응답 확인하기](#응답-확인하기)에서 정상 질문과 빈 질문을 비교한다. 서버를 끌 때는 실행 중인 터미널에서 **Control + C**를 누른다.

### 4. 터미널에서도 질문 보내기

서버를 켜 둔 채 `⌘ + T`로 새 탭을 열어 아래 명령을 실행한다. Swagger UI가 열리지 않을 때도 이 방법으로 API 동작을 확인할 수 있다.

```zsh
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/ask -H 'Content-Type: application/json' -d '{"question":"RAG란?"}'
```

`200 OK`와 `{"question":"RAG란?","length":5}`가 보이면 [15강 키워드 검색 연습](../../ROADMAP.md#15강-연습-데이터)으로 넘어간다.

### 다음 날 다시 시작하기

처음에 Git으로 내려받은 위치가 `~/my-rag`일 때의 예시다. 새로 설치할 필요 없이 아래 두 줄로 시작할 수 있다.

```zsh
cd ~/my-rag
.venv/bin/python -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

다른 PC에서 커밋하고 푸시한 변경을 가져오려면 서버 실행 전에 `git status`로 작업 중인 파일이 있는지 확인하고, 작업 폴더가 깨끗할 때 `git pull --ff-only`를 실행한다. `requirements.txt`가 바뀌면 3단계의 설치 명령도 다시 실행한다.

## Windows

### 1. PowerShell에서 처음 실행하기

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

`Uvicorn running on http://127.0.0.1:8000`이 보이면 터미널을 열어 둔 채 [응답 확인하기](#응답-확인하기)로 이동한다. 종료할 때는 그 창에서 `Ctrl+C`를 누른다.

### 2. 다음 날 다시 실행하기

저장소 최상위 폴더에서 시작한다. `git status`에 작업 중인 파일이 있다면 먼저 작업을 정리한다. 아래 예시는 로컬에 미완료 변경이 없는 경우다.

```powershell
git status
git pull --ff-only
.\.venv\Scripts\python.exe -m uvicorn main:app --app-dir examples/01-fastapi --host 127.0.0.1 --port 8000
```

기존에 노트만 받았고 `.venv`가 없다면 `git pull --ff-only` 이후 1번의 가상환경 생성과 패키지 설치를 먼저 진행한다. 의존성 파일이 변경됐다면 설치 명령을 다시 실행한다.

## 응답 확인하기

1. [상태 확인](http://127.0.0.1:8000/health)에서 `{"status":"ok"}`를 확인한다.
2. [Swagger UI](http://127.0.0.1:8000/docs)에서 **POST /ask → Try it out**을 선택한다.
3. 아래 두 요청을 한 번씩 입력하고 **Execute**를 누른다. 서버 터미널에서도 상태 코드를 확인한다.

| 요청 본문 | 기대 결과 |
| --- | --- |
| `{"question":"RAG란?"}` | 200 · `{"question":"RAG란?","length":5}` |
| `{"question":""}` | 422 · 최소 길이 검증 오류 |

브라우저에서 Swagger UI가 열리지 않으면 맥에서는 [터미널에서 질문 보내기](#4-터미널에서도-질문-보내기)를 참고한다. Windows에서는 서버를 켜 둔 채 **두 번째 PowerShell 창**에서 다음 요청을 보낸다.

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

## Linux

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
