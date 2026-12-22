# Docker로 배포한 첫 FastAPI

2026.12.22 · RAG 실습 노트 01

브라우저가 보낸 질문은 어디를 거쳐 Python 함수에 도착할까? 그 경로를 직접 연결하고, 잘못된 입력과 코드 오류를 구별하는 방법을 익혔다.

**오늘의 결과** — `GET /health`로 상태를 확인하고 `POST /ask`에 질문을 보내 글자 수를 받았다. 정상 요청에서 발생한 500 오류를 고친 뒤 같은 요청이 200으로 처리되는 것까지 확인했다. 문서 검색과 LLM 답변 생성은 다음 단계다.

> **읽는 법** — 명령어는 개인 실습 환경에서 재현할 수 있도록 정리했다. `lab-server`는 예시 SSH 별칭이다. 서버 명령은 Linux에서, PC 명령은 Windows PowerShell에서 실행한다. Docker 명령은 실행 권한이 있는 계정을 기준으로 썼다. 실습 환경에서 필요할 때만 `sudo`를 붙인다.

## 01. 요청 한 건의 이동 경로

`RAG란?`이라는 질문을 보내면 서버는 다섯 글자라고 답한다. 네트워크 연결과 데이터 검증을 따로 확인할 수 있도록 가장 단순한 동작부터 만들었다.

```text
PC 브라우저      127.0.0.1:18000/docs
      ↓          SSH 로컬 포트 포워딩
Linux 서버       127.0.0.1:8080
      ↓          Uvicorn이 HTTP 요청 수신
FastAPI          POST /ask → Question 검증 → ask() 실행
      ↓
JSON 응답        {"question":"RAG란?","length":5}
```

| 확인할 지점 | 직접 확인한 신호 |
| --- | --- |
| 서버에서 웹 서버까지 | `curl`로 파일을 요청하자 본문과 `200 OK`가 왔다. |
| PC에서 원격 서비스까지 | 브라우저에서 파일을 새로고침하자 서버 로그에 새 GET 요청이 찍혔다. |
| API 입력 검증 | 빈 문자열은 `422`로 거절됐다. |
| Python 함수 실행 | 잘못된 필드명을 고친 뒤 `POST /ask`가 `200`을 반환했다. |

**이번에 익힌 진단 순서** — 브라우저가 안 열리면 서버 안에서 먼저 요청한다. 서버 안에서 응답하면 터널을 확인한다. 서버가 500을 반환하면 요청은 이미 도착했으므로 애플리케이션 로그부터 읽는다.

## 02. 개발 환경과 Linux 권한

PC에서는 코드와 Git 이력을 관리하고, Linux 서버에서는 Docker로 프로그램을 실행했다. 실습용 코드와 데이터는 구분해서 보관했다.

### PC에서 개발 환경 준비

```powershell
# 새 프로젝트 폴더에서 처음 한 번만 실행
git init -b main
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip --version
git status
```

`venv`는 프로젝트가 사용하는 Python 패키지를 분리한다. `python -m pip`를 사용하면 현재 선택한 Python으로 pip를 실행한다. `.venv/`, 인증 정보, 원본 문서와 모델 데이터는 Git 추적 대상에서 제외한다.

### 서버에서 직접 읽은 권한

```bash
id -u
id -g
echo "$(id -u):$(id -g)"
umask
stat -c '%A %a %U %G %n' "$HOME"
```

`$(명령어)`는 안쪽 명령을 실행한 결과로 그 자리를 채운다. 예를 들어 UID와 GID가 모두 1000인 계정에서 `"$(id -u):$(id -g)"`는 `1000:1000`이 된다. `$PWD`는 현재 작업 디렉터리의 경로다.

| 표기 | 해석 |
| --- | --- |
| `d rwx --- ---` | 첫 글자 `d`는 디렉터리다. 이후 세 칸씩 소유자, 그룹, 기타 사용자 권한을 표시한다. |
| `r=4`, `w=2`, `x=1` | 디렉터리에서 r은 이름 목록 조회, w는 항목 변경, x는 진입과 경로 탐색에 쓰인다. 파일 생성에는 보통 w와 x가 모두 필요하다. |
| `700` | 소유자만 읽기·쓰기·진입 권한이 있다. |
| `750` | 그룹의 권한은 `r-x`다. 디렉터리에 들어가 목록을 볼 수 있지만 파일은 만들 수 없다. |
| `640` | 일반 파일 표기는 `-rw-r-----`다. 소유자는 읽고 쓰며 그룹은 읽을 수 있다. |

**왜 상위 폴더는 700인데 안쪽은 775였을까?** 상위 디렉터리의 권한은 경로를 통과할 수 있는 사람을 정한다. 새 파일의 권한은 프로그램이 요청한 권한과 `umask`의 영향을 받는다. 기본 ACL이 없는 실습 환경에서는 `umask 002`가 기타 사용자의 쓰기 권한을 제거했다.

| umask | 새 디렉터리의 일반적인 권한 | 새 일반 파일의 일반적인 권한 |
| --- | --- | --- |
| `002` | `775` | `664` |
| `022` | `755` | `644` |
| `027` | `750` | `640` |
| `077` | `700` | `600` |

`umask`는 비트 단위로 권한을 제거한다. 이미 만들어진 파일의 권한은 바뀌지 않는다. `chmod`는 접근 권한을, `chown`은 소유자와 그룹을 바꾼다.

### 같은 실험을 다시 해보기

```bash
lab=$(mktemp -d)
(
  cd "$lab" || exit 1
  umask 077
  mkdir private-folder
  touch private-file.txt
  stat -c '%A %a %n' private-folder private-file.txt
)
echo "$lab"
```

괄호 안은 별도의 셸이다. 이 안에서 바꾼 `umask`는 밖으로 나오면 원래 값이 유지된다. `mkdir A && 명령B`에서 A가 이미 존재해 생성이 실패하면 뒤의 명령도 실행되지 않는다. 실제로 이 때문에 소유권 변경 단계가 건너뛰어졌다.

## 03. 이미지와 컨테이너의 차이

이미지는 실행에 필요한 파일과 설정을 담은 읽기 전용 기반이다. 같은 이미지로 여러 컨테이너를 만들 수 있고 각 컨테이너가 수정한 파일은 기본적으로 분리된다.

### 같은 이미지, 다른 파일

```bash
docker pull alpine:3.22
docker run -it --name note-a --network none alpine:3.22 sh

# 컨테이너 A 안에서 파일을 만들고 종료
echo "Hello My RAG" > /tmp/hello.txt
exit

# 서버에서 같은 이미지로 새 컨테이너를 실행하면 파일이 없다
docker run --rm --network none alpine:3.22 cat /tmp/hello.txt
docker ps -a --filter "name=note-a"
docker start -ai note-a

# 다시 열린 컨테이너 A 안에서는 기존 파일이 보인다
cat /tmp/hello.txt
exit
```

프롬프트가 바뀌는 위치를 보면서 명령을 한 줄씩 실행한다. 새 컨테이너의 `No such file or directory`와 다시 시작한 A의 `Hello My RAG`를 비교한다. 이어서 직접 새 컨테이너를 만들었을 때는 같은 이름을 다시 사용해도 ID와 파일 상태가 달라졌다.

| 명령 | 역할 | 이번 실습에서 본 차이 |
| --- | --- | --- |
| `docker run` | 새 컨테이너를 생성하고 시작 | 같은 이미지를 써도 새 ID가 생긴다. |
| `docker stop` | 실행 중인 컨테이너 중지 | `--rm` 없이 만든 컨테이너는 쓰기 계층이 남는다. |
| `docker start -ai` | 기존 컨테이너 시작 및 입출력 연결 | 기존 파일이 남고 시작 명령이 다시 실행된다. |
| `docker rm` | 중지된 컨테이너 삭제 | 컨테이너 내부에만 저장한 파일도 함께 사라진다. |
| `docker run --rm` | 종료 시 해당 컨테이너 자동 삭제 | 짧은 테스트에 유용하다. 실패 직후 로그를 조사할 때는 생략한다. |
| `docker logs --tail 30 이름` | 최근 로그 조회 | `-f`를 붙이면 새 로그를 계속 볼 수 있다. |

**소켓 권한도 파일 권한이다.** Docker CLI는 보통 `/var/run/docker.sock`을 통해 데몬에 요청을 보낸다. `srw-rw----`의 `s`는 소켓이며 `660`은 소유자와 그룹에 읽기·쓰기 권한을 준다. 접근 오류가 나면 `id`와 `ls -l /var/run/docker.sock`으로 현재 권한부터 확인한다.

## 04. Bind Mount로 파일 유지하기

컨테이너에 `/tmp/normal.txt`와 `/work/hello.txt`를 만들었다. 컨테이너를 삭제한 뒤 호스트에 연결한 `hello.txt`만 남았다. 호스트에서 추가한 문장도 새 컨테이너 안에 그대로 보였다.

```bash
mkdir -p "$HOME/my-rag-lab/files"
cd "$HOME/my-rag-lab/files"
echo "Hello Bind Mount" > hello.txt
echo "Modified by Server" >> hello.txt

docker run --rm --network none \
  --user "$(id -u):$(id -g)" \
  --mount type=bind,src="$PWD",dst=/work,readonly \
  alpine:3.22 cat /work/hello.txt
```

- `>`는 내용을 새로 쓰고 `>>`는 끝에 덧붙인다.
- `src`는 호스트의 경로다. `dst`는 컨테이너가 그 경로를 보는 위치다.
- `--user`는 컨테이너 프로세스를 지정한 UID와 GID로 실행한다.
- `readonly`를 붙이면 호스트에서 쓰기 권한이 있어도 이 마운트를 통해 쓸 수 없다. 실습 중 `touch /work/test.txt`가 `Read-only file system`으로 실패한 이유다.

| 비교 | Dockerfile의 COPY | Bind Mount |
| --- | --- | --- |
| 적용 시점 | 이미지 빌드 시 | 컨테이너 생성 시 |
| 원본 변경 | 다시 빌드해야 새 이미지에 반영된다. | 연결된 파일의 변경을 볼 수 있다. 실행한 코드의 재로딩은 별개다. |
| 사용 예 | 배포할 애플리케이션 코드 | 개발 중인 코드, 읽기 전용 문서, 모델과 데이터 저장 경로 |

바인드 마운트는 같은 파일을 공유한다. 쓰기가 허용된 경로에서 원본을 삭제하면 호스트에서도 사라지므로 별도의 백업이 필요하다.

## 05. Docker 네트워크와 SSH 터널

`--network none`에서 보이는 `lo`는 컨테이너 자신의 루프백이다. `bridge`에서는 `eth0`와 컨테이너 IP가 추가됐다. Linux에서 `host` 모드를 사용하면 서버의 네트워크를 공유한다.

### 같은 127.0.0.1이 두 번 등장하는 이유

**PC의 새 PowerShell 창**에서 실행하는 예시다. 원격 서비스가 실행 중이어야 하며 SSH 서버에서 해당 목적지로의 전달을 허용해야 한다.

```powershell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18000:127.0.0.1:8080 lab-server
```

| 위치 | 뜻 |
| --- | --- |
| 첫 번째 `127.0.0.1:18000` | 내 PC에서 브라우저가 접속할 주소 |
| 두 번째 `127.0.0.1:8080` | SSH 서버가 연결할 서버 자신의 로컬 주소 |
| `-L` | 내 PC에서 받은 TCP 연결을 원격 목적지로 전달 |
| `-N` | 원격 셸 명령을 실행하지 않고 터널을 유지 |

`echo "ssh ..."`는 명령문을 화면에 출력한다. 실제 연결은 PC에서 `ssh`로 시작하는 명령을 실행해야 열린다. 터널 창에서 `Ctrl+C`를 누르면 터널이 종료된다. 서버의 백그라운드 컨테이너는 계속 동작한다.

### 서버는 200인데 브라우저는 열리지 않았던 이유

서버에서 파일을 요청하면 200이 왔지만 SSH가 전달 요청을 거절했다. PC의 포트가 열렸더라도 원격 목적지 연결은 실패할 수 있었다. SSH 정책을 그대로 유지하고 허용된 루프백 주소에 실습 웹 서버를 따로 실행했다. 브라우저에서 두 줄이 보였고, 원본 수정 후 새로고침하자 추가 문장과 새 요청 로그가 확인됐다.

참고 자료 · [Docker 네트워크](https://docs.docker.com/engine/network/drivers/bridge/) · [Host 모드](https://docs.docker.com/engine/network/drivers/host/) · [OpenSSH 포트 포워딩](https://man.openbsd.org/ssh.1)

## 06. Dockerfile과 빌드 캐시

### 태그와 이미지 ID 비교

| 태그 | 관찰 결과 | 해석 |
| --- | --- | --- |
| `1.0` | 최초 이미지 | 소스 파일이 이미지 안에 복사됐다. |
| `2.0` | 1.0과 동일한 ID | 이때 두 이름이 같은 이미지를 가리켰다. |
| `2.1` | 새 ID | 소스 코드를 바꾸고 다시 빌드하자 결과가 달라졌다. |

태그는 이미지를 가리키는 이름이다. 태그를 달리 붙였다고 해서 이미지 내용이 달라지지는 않는다. 실제로 `1.0`과 `2.0`을 비교해 같은 ID를 확인했다.

```bash
# 실습 이미지를 빌드해 둔 환경에서 ID 대조
docker image ls myrag-lab
docker image inspect --format '{{.Id}}' myrag-lab:1.0 myrag-lab:2.0 myrag-lab:2.1
```

`docker build -t 이름:태그 .`에서 마지막 점은 빌드에 사용할 파일의 범위인 **빌드 컨텍스트**다. 기본적으로 그 최상위의 `Dockerfile`을 읽는다. 파일명이 다르면 `-f Dockerfile.dev`처럼 지정한다.

| 지시어 | 실행 시점과 역할 |
| --- | --- |
| `FROM` | 기반 이미지를 선택한다. 서버 기본 Python을 바꾸지 않고 컨테이너에서 3.12를 사용했다. |
| `WORKDIR` | 이후 작업이 이뤄질 이미지 내부 디렉터리를 지정한다. |
| `COPY` | 빌드 컨텍스트의 파일을 이미지로 복사한다. |
| `RUN` | 이미지를 만들면서 패키지 설치 등의 작업을 실행한다. |
| `CMD` | 생성된 컨테이너가 시작할 때 사용할 기본 명령을 정한다. |

### 소스 수정 때마다 패키지를 다시 설치하지 않으려면

먼저 `requirements.txt`만 복사해 라이브러리를 설치한다. 자주 수정하는 `main.py`는 그 뒤에 복사한다. 기반 이미지와 앞 단계의 입력이 그대로면 Docker가 설치 단계를 재사용할 수 있다. `pip --no-cache-dir`는 pip의 다운로드 캐시를 제어하며 Docker 레이어 캐시는 별도로 동작한다.

참고 자료 · [Docker 빌드 캐시](https://docs.docker.com/build/cache/optimize/) · [Bind Mount](https://docs.docker.com/engine/storage/bind-mounts/)

## 07. FastAPI로 질문 받기

이번 실습의 핵심은 입력과 출력의 규칙을 정하는 것이다. FastAPI가 URL과 함수를 연결하고, Pydantic이 입력을 검사하고, Uvicorn이 HTTP 요청을 받는다. GET으로는 서비스 상태를 읽고 POST로는 처리할 질문을 JSON 형식의 본문에 담아 보냈다.

| API | 입력 | 예상 결과 |
| --- | --- | --- |
| `GET /health` | 없음 | `200`과 `{"status":"ok"}` |
| `POST /ask` | `{"question":"RAG란?"}` | `200`과 `{"question":"RAG란?","length":5}` |
| `POST /ask` | `{"question":""}` | `422`와 검증 오류 설명 |
| `GET /docs` | 브라우저 주소 입력 | Swagger UI에서 요청을 직접 실행 |

### 세 파일로 다시 만들기

별도의 빈 폴더에 아래 세 파일을 같은 깊이로 저장한다. 예시는 실습 때 사용한 버전으로 고정했다. `vi 파일명`으로 열었다면 `i`로 입력하고 `Esc`를 누른 뒤 `:wq`로 저장한다.

**requirements.txt**

```text
fastapi==0.168.4
uvicorn==0.58.0
pydantic==2.14.4
```

**main.py**

```python
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="My RAG API")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(body: Question):
    return {"question": body.question, "length": len(body.question)}
```

`@app.post("/ask")`는 들어온 POST 요청을 `ask` 함수에 연결한다. `body: Question`은 요청 데이터의 형태를 지정한다. `Field`는 문자열의 길이를 1~500자로 제한한다. 이 코드에서는 공백만 있는 문자열도 길이가 1 이상이면 검증을 통과한다.

**Dockerfile**

```dockerfile
FROM python:3.12-alpine
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY main.py .
CMD ["python", "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8080"]
```

`main:app`에서 `main`은 `main.py`라는 모듈을, `app`은 파일 안에서 만든 FastAPI 객체를 가리킨다.

### 빌드하고 상태 확인하기

Linux 전용 실습 예시다. `8080`은 비어 있고 사용이 허용된 포트여야 한다. 이미 실행 중인 서비스가 있다면 먼저 용도를 확인한다. 기존 실습과 구분하도록 예시 컨테이너 이름을 따로 지정했다.

```bash
docker build -t rag-notes-api:1.1 .
docker run --rm --network none rag-notes-api:1.1 \
  python -c 'from main import app; print(app.title)'

docker run -d --name rag-notes-api \
  --network host --user "$(id -u):$(id -g)" \
  --cap-drop ALL rag-notes-api:1.1

docker logs --tail 20 rag-notes-api
# 로그에 서버 시작 메시지가 보이면 실행
curl --noproxy '*' -i http://127.0.0.1:8080/health
```

첫 번째 `docker run`은 네트워크 연결 없이 모듈을 불러오는지 확인한다. 두 번째 명령은 백그라운드에서 실제 서버를 시작한다. `host` 모드는 호스트 네트워크를 공유하므로 이 예제에서는 Uvicorn이 서버의 루프백 주소에서만 요청을 받게 했다.

### 질문을 보내고 응답 보기

```bash
curl --noproxy '*' -i http://127.0.0.1:8080/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"RAG란?"}'
```

```json
{"question":"RAG란?","length":5}
```

PC에서는 앞에서 설명한 SSH 터널을 열고 `http://127.0.0.1:18000/docs`로 접속한다. `POST /ask` → **Try it out** → 요청 JSON 입력 → **Execute** 순으로 테스트한다. 빈 문자열도 보내 정상 입력과 비교한다.

실습용 서버를 종료할 때는 자신이 생성한 `rag-notes-api` 컨테이너만 `docker stop rag-notes-api`로 중지한다. 기존 컨테이너를 그대로 재시작하려면 `docker start rag-notes-api`를 사용한다.

참고 자료 · [FastAPI 첫 단계](https://fastapi.tiangolo.com/tutorial/first-steps/) · [요청 본문 검증](https://fastapi.tiangolo.com/tutorial/body/) · [FastAPI와 Docker](https://fastapi.tiangolo.com/deployment/docker/)

## 08. 500 오류를 고친 과정

### 질문은 정상인데 서버가 실패했다

`/docs`가 열리고 정상적인 질문도 보낼 수 있었지만 `POST /ask`의 응답은 500이었다. 같은 API에 빈 문자열을 보내면 422가 돌아왔다. 입력 검증을 통과하고 나서 실행하는 코드에 문제가 있을 것으로 보고 로그의 마지막 예외부터 확인했다.

```text
File "/app/main.py", line 18, in ask
    "question": body.quesion,
AttributeError: 'Question' object has no attribute 'quesion'.
Did you mean: 'question'?
```

**실습 당시 코드**에서 18번째 줄에 `t`가 빠져 있었다. Python은 함수가 실행돼 해당 속성을 읽는 시점에야 오류를 냈다. 그래서 서버 시작과 모듈 불러오기는 성공했고 정상 질문을 처리하는 중에 실패했다.

```diff
- "question": body.quesion,
+ "question": body.question,
```

1. `docker logs --tail 30`에 실습 컨테이너 이름을 붙여 마지막 예외와 앱의 파일 위치를 찾았다.
2. `cat -n main.py`로 요청 모델에 선언한 이름과 실제 참조한 이름을 대조했다.
3. 필드명을 고쳐 새 이미지 `1.1`을 만들었다. 기존 컨테이너를 중지하고 새 이미지로 컨테이너를 생성했다.
4. 새 컨테이너의 로그에서 `GET /docs` 성공과 `POST /ask` 두 건의 200 응답을 확인했다.

**핵심** — `COPY`로 넣은 코드를 수정했을 때는 새 이미지로 컨테이너를 만들어야 한다. `docker restart`는 기존 컨테이너의 이미지를 바꾸지 않는다.

### 다음에 같은 증상이 보이면

| 증상 | 먼저 볼 곳 | 실습에서 찾은 원인과 해결 |
| --- | --- | --- |
| `mkdir: File exists` | `ls -ld`로 경로 종류와 소유자 확인 | 앞 명령이 실패해 `&&` 뒤의 소유권 변경이 실행되지 않았다. |
| `Read-only file system` | 마운트 옵션 확인 | `readonly`를 적용해 쓰기가 거절됐다. 의도한 테스트 결과였다. |
| 컨테이너 ID는 보였지만 조회 불가 | `docker ps -a`와 시작 명령 | `--directoy` 오타로 프로그램이 종료되고 `--rm`으로 컨테이너가 사라졌다. `--directory`로 고쳤다. |
| 서버는 200, PC는 연결 실패 | PC 터널 실행 여부와 SSH 오류 | 허용된 전달 목적지를 확인했다. 브라우저 새로고침과 서버 로그를 함께 대조했다. |
| `422` | 요청 JSON의 필드명, 자료형, 길이 | 빈 질문이 최소 길이 규칙에 걸렸다. |
| `500` | 로그의 마지막 예외와 내 소스 파일 경로 | `body.quesion`을 `body.question`으로 바꿨다. |

## 09. 다시 설명해 보기

<details>
<summary>1. 상위 디렉터리가 700인데 안쪽에 775 폴더가 생긴 이유는?</summary>

기본 ACL이 없는 실습 환경에서 디렉터리 생성 요청 권한 777에 umask 002가 적용됐다. 다른 일반 사용자는 상위 폴더를 통과할 수 없으므로 이 경로로는 안쪽에 들어갈 수 없다.

</details>

<details>
<summary>2. 같은 이미지로 만든 컨테이너 두 개가 파일을 공유하려면?</summary>

두 컨테이너에서 같은 호스트 디렉터리를 바인드 마운트하거나 같은 볼륨을 연결한다. 기본 쓰기 계층은 각각 독립적이다.

</details>

<details>
<summary>3. SSH 터널을 종료하면 Docker 컨테이너는 어떻게 될까?</summary>

PC의 전달 경로가 닫힌다. 이번 실습처럼 독립적으로 실행한 백그라운드 컨테이너는 계속 동작한다.

</details>

<details>
<summary>4. 이미지를 새로 빌드해도 이전 코드가 실행될 수 있는 이유는?</summary>

기존 컨테이너를 다시 시작하면 처음 생성할 때 지정한 이미지가 쓰인다. 새 이미지 태그로 컨테이너를 다시 생성해야 한다.

</details>

<details>
<summary>5. 빈 질문에서 422가, 정상 질문에서 500이 나온 이유는?</summary>

빈 질문은 입력 검증 단계에서 거절됐다. 정상 질문은 함수에 진입한 뒤 오타가 있는 속성을 읽으면서 예외가 발생했다. 검증과 실제 처리 코드는 서로 다른 단계다.

</details>

### 다음 실습

질문에 포함된 단어와 일치하는 공개 문서 한 조각을 찾고, 응답에 해당 문서의 제목과 근거 문장을 넣어 본다. 검색이 실패했을 때도 정해진 응답을 돌려주도록 설계한다.
