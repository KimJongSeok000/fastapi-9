
# ***그냥 풀어보기 문제

"""
복습 - pydantic 모델
범위 : BaseModel, 타입 검증과 변환, ValidationError, model_dump, 중첩 모델, Field 검증, field_validator

각 문제의 # TODO 부분을 채운 뒤 실행해서 결과를 확인하세요.
"""
from pydantic import BaseModel, Field, ValidationError, field_validator


# ------------------------------------------------------------
# 문제 1. 상품 모델 만들기
# ------------------------------------------------------------
# Product 모델을 만드세요.
# - name : 문자열, 필수
# - price : 정수, 필수, 0보다 커야 함
# - stock : 정수, 기본값 0, 0 이상
# - tags : 문자열 리스트, 기본값 빈 리스트 (default_factory 사용)
# 그리고 아래 dict 를 model_validate 로 Product 객체로 만든 뒤
# model_dump() 결과를 출력하세요.

product_data = {"name": "무선 마우스", "price": 25000}

class Product(BaseModel):
    name:str
    price:int = Field(gt=0)
    stock:int = Field(default=0, ge=0)
    tag:list[str] = Field(default_factory=list)

p1 = Product.model_validate(product_data)
print(p1.model_dump())



# ------------------------------------------------------------
# 문제 2. 결과 예측하기 (타입 변환)
# ------------------------------------------------------------
# 아래 Member 모델에 대해 1)~5) 가 성공할지 실패할지 먼저 주석으로 예측한 뒤
# 실행해서 확인하세요. 성공하면 객체를, 실패하면 오류 메시지를 출력합니다.

class Member(BaseModel):
    id: int
    nickname: str
    point: int | None = None


cases = [
    {"id": "7", "nickname": "kim"}, # 1) 예측 : 성공
    {"id": 7.5, "nickname": "kim"}, # 2) 예측 : 실패
    {"id": 7, "nickname": 123}, # 3) 예측 : 실패
    {"id": 7, "nickname": "kim", "point": None}, # 4) 예측 :성공
    {"id": 7, "nickname": "kim", "age": 20}, # 5) 예측 : 성공
    ]

for i, data in enumerate(cases, 1):
    try:
        print(i, Member(**data))
    except ValidationError as e:
        print(i, "실패 :", e.errors()[0]["msg"])



# ------------------------------------------------------------
# 문제 3. 검증 오류 정리해서 출력하기
# ------------------------------------------------------------
# Member 모델에 아래 데이터를 넣으면 오류가 2개 발생합니다.
# try / except 로 ValidationError 를 잡아서
# "필드이름 : 메시지" 형태로 한 줄씩 출력하세요.
# (힌트 : e.errors() 의 각 항목에서 loc, msg 사용)

bad_member = {"id": "abc"}

try:
    print(Member(**bad_member))
except ValidationError as e:
    for err in e.errors():
        print(err['loc'], ":", err['msg'])



# ------------------------------------------------------------
# 문제 4. 중첩 모델
# ------------------------------------------------------------
# Address, Student 모델을 만드세요.
# Address : city(문자열), zipcode(문자열, 정확히 5글자)
# Student : name(문자열), address(Address), scores(정수 리스트, 각 점수 0~100)
# 4-1) student_data 로 Student 를 만들고 도시 이름과 점수 평균을 출력하세요.
# 4-2) zipcode 를 "1234" 로 바꿔서 만들 때 오류의 loc 를 출력하세요.
# 중첩 모델에서는 loc 가 어떻게 나오는지 확인합니다.

student_data = {
    "name": "이순신",
    "address": {"city": "서울", "zipcode": "04524"},
    "scores": [90, 85, 77],
    }

class Address(BaseModel):
    city:str
    zipcode:str = Field(min_length=5, max_length=5)

class Student(BaseModel):
    name:str
    address:Address
    scores:list[int]

    @field_validator('scores')
    @classmethod
    def check_scores(cls, v:list[int]) -> int:
        for score in v:
            if not 0 <= score <= 100:
                raise ValueError('0 ~ 100 사이의 숫자입력')
        return v



# ------------------------------------------------------------
# 문제 5. field_validator 와 model_dump 옵션
# ------------------------------------------------------------
# SignUp 모델을 만드세요.
# - username : 문자열, 앞뒤 공백 제거 후 저장, 공백이 중간에 있으면 오류
# ('아이디에 공백을 넣을 수 없습니다')
# - password : 문자열, 8글자 이상
# - email : 문자열
# 5-1) SignUp(username=" hong ", password="12345678", email="h@a.com") 을 만들고
# password 를 제외한 dict 를 출력하세요. (model_dump 의 exclude)
# 5-2) 같은 객체를 JSON 문자열로 출력하세요.
# 5-3) username="hong gil" 로 만들 때 나오는 오류 메시지를 출력하세요.

class SignUp(BaseModel):
    username:str
    password:str = Field(min_length=8)
    email:str

    @field_validator('username')
    @classmethod
    def check_username(cls, value:str) -> str:
        v = value.strip()
        if " " in v:
            raise ValueError('아이디에 공백을 넣을 수 없습니다')
        return v

user1 = SignUp(username=" hong ", password="12345678", email="h@a.com")
print(user1.model_dump(exclude={"password"}))
print(user1.model_dump_json(exclude={"password"}))

try:
    user2 = SignUp(username="hong gil", password="12345678", email="h@a.com")
except ValidationError as e:
    print(e)