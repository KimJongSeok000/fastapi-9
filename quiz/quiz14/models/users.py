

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

