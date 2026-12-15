# 웹 기본 개념

## 1. 클라이언트와 서버

```
 [클라이언트]                         [서버]
 브라우저, 앱, 파이썬 코드   ── 요청(Request) ──▶   웹 서버 (우리가 만들 FastAPI)
                          ◀── 응답(Response) ──    DB 조회, 계산, 파일 읽기 ...
```

- **클라이언트** : 요청을 보내는 쪽 (브라우저, 모바일 앱, `requests` 로 호출하는 파이썬 코드)
- **서버** : 요청을 받아서 처리하고 응답을 돌려주는 쪽
- 파이썬 과정 `util/web01.py` 에서 `requests.get()` 으로 python.org 에 요청을 보냈을 때 → 우리가 클라이언트, python.org 가 서버
- 이번 과정에서는 **서버를 직접 만든다**

## 2. URL 구조

```
http://127.0.0.1:8000/todo/1?done=true
└┬─┘   └───┬───┘ └┬─┘└──┬──┘└───┬───┘
 프로토콜   호스트   포트  경로     쿼리 스트링
```

| 부분 | 설명 | 예 |
|---|---|---|
| 프로토콜 | 통신 규칙 | http, https |
| 호스트 | 서버 주소 | 127.0.0.1 (= localhost, 내 컴퓨터), www.python.org |
| 포트 | 서버 안에서 프로그램을 구분하는 번호 | 8000 (FastAPI 개발 기본), 80 (http), 443 (https), 5432 (PostgreSQL) |
| 경로(path) | 서버 안의 자원 위치 | /todo/1 |
| 쿼리 스트링 | `?` 뒤의 `이름=값` 목록, `&` 로 구분 | ?done=true&page=2 |

## 3. HTTP 요청과 응답

HTTP : 클라이언트와 서버가 주고받는 메시지 형식(약속)

### 요청 (Request)

```
POST /todo HTTP/1.1                  ← 요청 줄 : 메서드 + 경로
Host: 127.0.0.1:8000                 ← 헤더 : 부가 정보
Content-Type: application/json

{"id": 1, "item": "FastAPI 공부"}     ← 바디 : 보내는 데이터 (GET 은 보통 없음)
```

### 응답 (Response)

```
HTTP/1.1 200 OK                      ← 상태 줄 : 상태 코드
content-type: application/json       ← 헤더

{"message": "Todo added successfully."}   ← 바디
```

## 4. HTTP 메서드

같은 경로라도 **메서드**에 따라 하는 일이 다르다

| 메서드 | 의미 | CRUD | 바디 | 예 |
|---|---|---|---|---|
| GET | 조회 | Read | X | GET /todo → 목록 조회 |
| POST | 생성 | Create | O | POST /todo → 새 todo 추가 |
| PUT | 전체 수정 | Update | O | PUT /todo/1 → 1번 todo 수정 |
| PATCH | 일부 수정 | Update | O | PATCH /todo/1 → 1번 todo 의 일부 값만 수정 |
| DELETE | 삭제 | Delete | X | DELETE /todo/1 → 1번 todo 삭제 |

- 브라우저 주소창에 URL 을 입력하면 항상 **GET** 요청
- POST, PUT, DELETE 는 주소창으로 보낼 수 없음 → HTML form, 자바스크립트 fetch, 파이썬 requests, FastAPI 문서 화면(/docs) 으로 보낸다

## 5. 상태 코드

| 범위 | 의미 | 자주 쓰는 코드 |
|---|---|---|
| 1xx | 정보 | 거의 안 씀 |
| 2xx | 성공 | 200 OK, 201 Created(생성 성공), 204 No Content(성공, 바디 없음) |
| 3xx | 다른 곳으로 이동 | 301, 302, 303 See Other(폼 제출 후 이동), 307 |
| 4xx | **클라이언트** 잘못 | 400 Bad Request, 401 Unauthorized(로그인 필요), 403 Forbidden(권한 없음), 404 Not Found, 405 Method Not Allowed, 409 Conflict(중복), 422 Unprocessable Content(입력값 검증 실패 - FastAPI 가 자주 보냄) |
| 5xx | **서버** 잘못 | 500 Internal Server Error(서버 코드 오류), 503 Service Unavailable |

## 6. JSON

- 서버와 클라이언트가 데이터를 주고받을 때 가장 많이 쓰는 형식
- 파이썬의 딕셔너리/리스트와 모양이 거의 같다 (파이썬 과정 `util/web01.py`, `practice/util/p50_json_parse.py`)

| JSON | 파이썬 |
|---|---|
| `{"a": 1}` 객체 | dict |
| `[1, 2]` 배열 | list |
| `"문자"` (큰따옴표만) | str |
| `10`, `3.5` | int, float |
| `true` / `false` | True / False |
| `null` | None |

- FastAPI 는 파이썬 dict, list, pydantic 모델을 반환하면 **자동으로 JSON 으로 바꿔서** 응답한다

## 7. 개발자 도구로 요청/응답 보기

- 브라우저에서 F12 → Network(네트워크) 탭 → 새로고침
- 요청 하나를 클릭하면 Headers(메서드, 상태 코드, 헤더), Response(응답 바디) 를 볼 수 있다
