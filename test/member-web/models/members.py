# 회원 모델

from pydantic import BaseModel, EmailStr, Field


# 화면 form 에서 받는 값 (추가, 수정 공통) : id 는 DB 가 만들어 주니까 없음
class MemberForm(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str | None = None


# DB 의 member 테이블 한 행 = MemberForm + id
class Member(MemberForm):
    id: int
