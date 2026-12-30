

from pydantic import BaseModel, EmailStr
from models.events import Event     #외부 파일에서 모델 import
from sqlmodel import SQLModel

# users 테이블의 한 행 데이터 담당
class User(SQLModel):
    id: int
    email: str
    password: str


# 회원가입에 사용 (회원가입 요청시 이메일 형식 검증)
class UserCreate(SQLModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"email": "fastapi@packt.com", "password": "strong!!!"}
            ]
        }
    }


# 로그인에 사용
class UserSignIn(SQLModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"email": "fastapi@packt.com", "password": "strong!!!"}
            ]
        }
    }

# ## 문제4) 회원 목록 (비밀번호 숨기기)
# - models/users.py 에 `UserOut` (id, email) 모델
# - `GET /user/` : `SELECT id, email FROM users` → `list[UserOut]`
# (ORM 버전은 전부 읽고 응답 모델이 걸렀지만, SQL 은 처음부터 필요한 컬럼만)
class UserOut(SQLModel):
    id: int
    email: str

## 문제5) 이벤트 수 통계
# `GET /user/stats` : 회원별 이벤트 수 `[{"email": "a@b.com", "count": 2}, ...]`
# - 이벤트가 없는 회원도 0 으로 나오게 `LEFT JOIN` + `GROUP BY` (문제1 의 3번 SQL)
# - 응답 모델 `UserStat` (email, count)
class UserStat(SQLModel):
    email: str
    count: int