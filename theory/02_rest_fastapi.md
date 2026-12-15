# REST API 와 FastAPI 소개

## 1. API

- API (Application Programming Interface) : 프로그램끼리 정해진 방법으로 기능을 주고받는 창구
- **웹 API** : HTTP 로 요청하면 데이터(JSON)를 돌려주는 서버
  - 웹 페이지(HTML) 를 돌려주는 서버 → 사람이 브라우저로 본다
  - 웹 API (JSON) 를 돌려주는 서버 → 프로그램(앱, 프론트엔드, 다른 서버)이 받아서 쓴다
- 예) 날씨 API, 공공데이터 API, OpenAI API → 나중에 만들 AI 서비스도 FastAPI 로 API 서버를 만든다

## 2. REST

REST : 웹 API 를 설계하는 대표적인 규칙(스타일)

1. **자원(Resource)은 URL 로** 표현한다 (명사, 복수형)
2. **행위는 HTTP 메서드로** 표현한다
3. 결과는 **상태 코드**로 알려준다

| 하고 싶은 일 | REST 스타일 | 안 좋은 예 |
|---|---|---|
| 이벤트 목록 조회 | `GET /events` | `GET /getEventList` |
| 1번 이벤트 조회 | `GET /events/1` | `GET /event?action=get&id=1` |
| 이벤트 생성 | `POST /events` | `POST /createEvent` |
| 1번 이벤트 수정 | `PUT /events/1` | `POST /updateEvent/1` |
| 1번 이벤트 삭제 | `DELETE /events/1` | `GET /deleteEvent/1` |

- REST 규칙을 따르는 API → **RESTful API**

## 3. 파이썬 웹 프레임워크 비교

| | Django | Flask | FastAPI |
|---|---|---|---|
| 등장 | 2005 | 2010 | 2018 |
| 특징 | 관리자 화면, ORM, 로그인 등 다 들어있음 (풀스택) | 최소 기능만, 필요한 것은 확장으로 | API 서버에 특화, 빠름 |
| 비동기 | 일부 지원 | 일부 지원 | 기본 지원 (async) |
| 입력값 검증 | Form, Serializer | 직접 / 확장 | **타입 힌트 + pydantic 으로 자동** |
| API 문서 | 확장 필요 | 확장 필요 | **자동 생성 (/docs)** |

### FastAPI 를 쓰는 이유

1. **빠르다** : 비동기(async) 처리, Starlette(웹) + pydantic(데이터) 기반
2. **코드가 짧다** : 함수에 타입 힌트만 적으면 검증, 변환, 문서가 자동
3. **자동 문서** : `/docs` (Swagger UI), `/redoc` 에서 API 를 바로 테스트
4. AI 서비스(LLM, RAG) 백엔드에서 가장 많이 쓰는 파이썬 프레임워크

## 4. ASGI 와 uvicorn

```
 브라우저 ──HTTP──▶ uvicorn (웹 서버, ASGI 서버) ──▶ FastAPI 앱 (우리가 작성한 파이썬 코드)
```

- FastAPI 는 "앱(코드)" 이고, 실제로 요청을 받아주는 **서버 프로그램**이 따로 필요하다 → **uvicorn**
- WSGI : 예전 파이썬 웹 표준 (Django, Flask). 동기 방식
- **ASGI** : 비동기를 지원하는 새 표준. FastAPI 는 ASGI 앱 → ASGI 서버(uvicorn)로 실행

```bash
uvicorn 파일이름:앱변수 --reload      # 예) uvicorn hello:app --reload
fastapi dev 파일이름.py               # FastAPI CLI (내부적으로 uvicorn 실행)
```

## 5. 이번 과정 흐름

| 장 | 만드는 것 |
|---|---|
| 1~4장 | todo API (라우팅, 데이터 검증, 응답, 오류 처리, 템플릿) |
| 5장 | 이벤트 플래너 API 구조 잡기 |
| 6장 | DB 연결 (PostgreSQL 버전 / MongoDB 버전) |
| 7장 | 회원가입, 로그인, JWT 인증 |
| 8장 | 테스트 |
| 9장 | 도커로 배포 |
