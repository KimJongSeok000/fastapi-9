# SQL 직접 작성으로 DB 다루기 (text + PostgreSQL)


## 1. ORM 과 SQL 직접 작성

| DB (DB 과정) | ORM (SQLModel, planner-sql) | SQL 직접 (text, planner-text) |
|---|---|---|
| `CREATE TABLE event (...)` | `class Event(SQLModel, table=True)` + `create_all` | `schema.sql` 파일을 그대로 실행 |
| 행(row) 1개 | 객체 1개 `Event(title=...)` | dict 1개 → `Event.model_validate(row)` |
| `INSERT INTO event ...` | `session.add(event)` + `commit()` | `session.execute(text("INSERT ..."), {값})` + `commit()` |
| `SELECT * FROM event WHERE id = 1` | `session.get(Event, 1)` | `text("SELECT ... WHERE id = :id")`, `{"id": 1}` |
| `UPDATE event SET title = ... WHERE id = 1` | 객체 값 바꾸고 `add()` + `commit()` | `text("UPDATE ... SET title = :title WHERE id = :id")` |
| `DELETE FROM event WHERE id = 1` | `session.delete(event)` + `commit()` | `text("DELETE FROM event WHERE id = :id")` |
| `COMMIT` / `ROLLBACK` | `session.commit()` / `rollback()` | 같음 |

### SQL 직접 작성의 장점
- 실행되는 SQL 이 코드에 그대로 보인다 → DB 과정에서 배운 SQL 을 바로 쓴다
- JOIN, GROUP BY, 서브쿼리 같은 복잡한 조회를 한 문장으로
- ORM 문법(select, where, col, func ...)을 따로 외우지 않아도 된다

### 단점 (그래서 신경 쓸 것)
- 컬럼 이름 오타는 실행해야 안다 → 테스트로 확인
- 결과를 모델로 바꾸는 일, 조건에 따라 SQL 을 조립하는 일을 직접 한다
- **값을 문자열로 이어 붙이면 SQL 인젝션** → 값은 반드시 `:이름` 으로 (아래 3장)
- DB 마다 문법이 조금 다르다 (`SERIAL`, `RETURNING` 은 PostgreSQL)

## 2. 쓰는 도구

ORM 을 안 써도 **엔진·세션은 그대로** 쓴다 (연결 관리, 작업 단위)

| 객체 | 역할 |
|---|---|
| **엔진** `create_engine(DB주소)` | DB 연결 관리. 앱에 하나 |
| **세션** `Session(engine)` | 작업 단위. SQL 실행 → commit. 요청마다 하나 |
| **`text("SQL")`** | SQL 문장 하나. `:이름` 자리에 값을 넣는다 |
| **`session.execute(text(...), {값})`** | 실행. 결과(Result)를 돌려준다 |

```
postgresql+psycopg://사용자:비밀번호@호스트:포트/DB이름 PostgreSQL (psycopg 드라이버 = DB 과정에서 쓴 것)
postgresql+psycopg://postgres:1234@localhost:5432/planner
```

## 3. 기본 모양

```python
from sqlmodel import Session, create_engine, text

engine = create_engine("postgresql+psycopg://postgres:1234@localhost:5432/practice", echo=True)

with Session(engine) as session:
# 저장 : RETURNING 으로 DB 가 붙인 id 를 바로 받는다
new_id = session.execute(
text("INSERT INTO event (title, location) VALUES (:title, :location) RETURNING id"),
{"title": "FastAPI 세미나", "location": "Zoom"},
).scalar_one()
session.commit() # commit 해야 저장된다

# 조회 : 한 행을 dict 처럼
row = session.execute(text("SELECT id, title, location FROM event WHERE id = :id"),
{"id": new_id}).mappings().first()
print(row["title"])
```

| 결과 꺼내기 | 의미 |
|---|---|
| `.mappings().first()` | 한 행을 dict 처럼 (없으면 None) |
| `.mappings().all()` | 여러 행 `[dict, dict ...]` |
| `.scalar_one()` | 값 하나 (COUNT, RETURNING id) |
| `.rowcount` | UPDATE / DELETE 로 바뀐 행 수 |
| `Model.model_validate(row)` | dict → pydantic 모델 객체 |

```python
# 절대 금지 : 값을 f-string 으로 붙이기 → ' OR '1'='1 같은 값이 SQL 문장이 된다
text(f"SELECT * FROM users WHERE email = '{email}'")
# 바인딩 : 값은 SQL 과 따로 전달된다
text("SELECT * FROM users WHERE email = :email"), {"email": email}
```