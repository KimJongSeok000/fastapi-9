

from pydantic import BaseModel, EmailStr
from models.events import Event     #외부 파일에서 모델 import


# 회원가입에 사용
class User(BaseModel):
    email: EmailStr
    password: str
    events: list[Event] | None = None     # 이 사용자가 만든 이벤트 목록

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"email": "fastapi@packt.com", "password": "strong!!!", "events": []}
            ]
        }
    }


# 로그인에 사용
class UserSignIn(BaseModel):
    email: EmailStr
    password: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"email": "fastapi@packt.com", "password": "strong!!!"}
            ]
        }
    }


## 문제3) 회원 응답에서 비밀번호 숨기기
# - models/users.py 에 `UserOut` (email, events) 모델 추가
class UserOut(BaseModel):
    email: EmailStr
    events: list[Event] | None = None
