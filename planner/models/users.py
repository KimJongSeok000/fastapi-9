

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

