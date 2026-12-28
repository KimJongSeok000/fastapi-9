# 애플리케이션 구조화 (교재 5장)

## 1. 왜 구조화가 필요한가

1~4장의 todo 앱은 파일 3개(api.py, todo.py, model.py)였다. 기능이 늘어나면

- 한 파일에 라우트, 모델, DB 코드, 인증 코드가 섞여서 찾기 어렵다
- 여러 사람이 같은 파일을 고치면 충돌이 난다
- 테스트, 재사용이 어렵다

→ **역할별로 폴더(패키지)를 나눈다**

## 2. 이벤트 플래너 폴더 구조

```
planner/
├── main.py              시작 파일 : 앱 생성, 라우터 등록 (uvicorn main:app)
├── requirements.txt
├── database/            DB 연결, DB 작업 (6장)
│   ├── __init__.py
│   └── connection.py
├── models/              데이터 모델 (pydantic / DB 테이블·문서)
│   ├── __init__.py
│   ├── events.py
│   └── users.py
├── routes/              라우트 (APIRouter)
│   ├── __init__.py
│   ├── events.py
│   └── users.py
├── auth/                인증 : 비밀번호 해싱, JWT (7장)
└── tests/               테스트 (8장)
```

- `__init__.py` : 이 폴더가 **파이썬 패키지**라는 표시 (파이썬 과정 advanced/module/). 비어 있어도 된다
- import 는 planner 폴더 기준 : `from models.events import Event`, `from routes.users import user_router`
  → 그래서 **planner 폴더에서 실행**한다 (`cd planner` → `uvicorn main:app --reload`)

## 3. 계층(역할) 나누기

```
요청 ─▶ routes (경로, 입력 받기, 응답 만들기)
           │ 사용
           ▼
        models (데이터 모양, 검증)
           │
           ▼
        database (저장, 조회)  ← 6장
```

| 계층 | 하는 일 | 하지 않는 일 |
|---|---|---|
| routes | URL, 메서드, 상태 코드, 오류 응답 | DB 연결 세부 코드 |
| models | 필드, 타입, 검증, 예시 | HTTP 처리 |
| database | DB 연결, CRUD | HTTP 상태 코드 |

## 4. 이벤트 플래너 기능 (5장 ~ 9장)

| 기능 | 경로 | 장 |
|---|---|---|
| 회원가입 | POST /user/signup | 5 |
| 로그인 | POST /user/signin | 5 → 7장에서 JWT 토큰 발급 |
| 이벤트 목록 | GET /event/ | 5 |
| 이벤트 조회 | GET /event/{id} | 5 |
| 이벤트 생성 | POST /event/new | 5 → 7장에서 로그인한 사용자만 |
| 이벤트 수정 | PUT /event/{id} | 6 |
| 이벤트 삭제 | DELETE /event/{id} | 5 |

- 5장 : 데이터를 리스트/딕셔너리에 저장 (서버 재시작하면 사라짐)
- 6장 : DB 에 저장 → `planner-sql` (PostgreSQL)