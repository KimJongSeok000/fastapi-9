# [FastAPI 퀴즈2 - pydantic 모델]


# 실행 : python quiz/quiz02.py

from pydantic import BaseModel, Field, ValidationError, EmailStr, field_validator
from typing import Optional


# 문제1)
# 도서 모델 Book 을 만드세요.
#   - title : 문자열 (필수)
#   - author : 문자열 (필수)
#   - price : 정수, 0 이상
#   - published : 정수(출판 연도), 생략하면 None
# Book(title='파이썬 코딩 도장', author='남재윤', price=32000) 을 만들어 출력하고,
# model_dump() 결과도 출력하세요.

class Book(BaseModel):
    title:str
    author:str
    price:int = Field(ge=0)
    published:int|None = None

print(Book(title='파이썬 코딩 도장', author='남재윤', price=32000))
print(Book(title='파이썬 코딩 도장', author='남재윤', price=32000).model_dump())

# 강의내용
class Book(BaseModel):
    title:str
    author:str
    price:int = Field(ge=0)
    # published:int = None
    published:int | None = None
    # published:Optional[int] = None

b1 = Book(title='파이썬 코딩 도장', author='남재윤', price=32000) # 기본값으로 None이 들어갈때는 검증 제외
# b1 = Book(title='파이썬 코딩 도장', author='남재윤', price=32000, published=2021)
# b1 = Book(title='파이썬 코딩 도장', author='남재윤', price=32000, published=None)
# 생성/입력 시점에서 published가 int가 아니라 검증 오류 발생

print(b1)
print(b1.model_dump())


# 문제2)
# price 에 -1000 을 넣으면 어떤 오류가 나는지 try/except 로 잡아서
# 오류가 난 필드 이름과 메시지를 출력하세요.

try:
    Book(title='파이썬 코딩 도장', author='남재윤', price=-1000)
except ValidationError as e:
    print("검증실패 : ", e.error_count(), '개')
    for err in e.errors():
        print(' ', err['loc'], err['type'], err['msg'])

# 강의내용
try:
    b2 = Book(title='파이썬 코딩 도장', author='남재윤', price=-1000)
except ValidationError as e:
    print("검증실패 : ", e.error_count(), '개')
    for err in e.errors():
        print(' ', err['loc'], err['type'], err['msg'])


# 문제3)
# 주문 모델을 만드세요. (중첩 모델)
#   - OrderItem : name(문자열), quantity(정수, 1 이상), unit_price(정수, 0 초과)
#   - Order : order_id(정수), customer(문자열), items(OrderItem 리스트)
# 아래 딕셔너리로 Order 를 만들고, 주문 총액(수량 × 단가의 합)을 계산해서 출력하세요.
#   {"order_id": 1, "customer": "홍길동",
#    "items": [{"name": "아메리카노", "quantity": 2, "unit_price": 4500},
#              {"name": "케이크", "quantity": 1, "unit_price": 6500}]}
#   → 총액 15500

class OrderItem(BaseModel):
    name:str
    quantity:int = Field(ge=1)
    unit_price:int = Field(gt=0)

class Order(BaseModel):
    order_id:int
    customer:str
    items: list[OrderItem]

data = {"order_id": 1, "customer": "홍길동",
        "items": [{"name": "아메리카노", "quantity": 2, "unit_price": 4500},
        {"name": "케이크", "quantity": 1, "unit_price": 6500}]}

print(Order(**data))
total = sum(i.quantity * i.unit_price for i in Order(**data).items)
print('총액 ' + str(total))

# 강의내용
class OrderItem(BaseModel):
    name:str
    quantity: int = Field(ge=1)
    unit_price: int = Field(gt=0)

class Order(BaseModel):
    order_id: int
    customer: str
    items: list[OrderItem]

data = {"order_id": 1, "customer": "홍길동",
            "items": [{"name": "아메리카노", "quantity": 2, "unit_price": 4500},
            {"name": "케이크", "quantity": 1, "unit_price": 6500}]}

# order1 = Order(order_id=1, customer="홍길동", items= [{"name": "아메리카노", "quantity": 2, "unit_price": 4500}, {"name": "케이크", "quantity": 1, "unit_price": 6500}])
order1 = Order(**data)
print(order1)
order2 = Order.model_validate(data)
print(order2)

total = 0
for orderItem in order1.items:
    total = total + (orderItem.quantity * orderItem.unit_price)
print("총액 : ", total)

'''
"items": [
    {"name": "아메리카노", "quantity": 2, "unit_price": 4500},
    {"name": "케이크", "quantity": 1, "unit_price": 6500}]
'''


# 문제4)
# 회원 모델 Member 를 만드세요.
#   - user_id : 문자열, 4~12 글자
#   - email : 이메일 형식 (EmailStr)
#   - age : 정수
#   - age 는 field_validator 로 14 미만이면 '14세 이상만 가입할 수 있습니다' 오류
# 올바른 값 1개, 잘못된 값 1개를 넣어서 결과를 확인하세요.

class Member(BaseModel):
    user_id:str = Field(min_length=4, max_length=12)
    email:EmailStr
    age:int

    @field_validator('age')
    @classmethod
    def check_age(cls, value:int) ->int:
        if value <14:
            raise ValueError('14세 이상만 가입할 수 있습니다')
        return value

print(Member(user_id='member', email='abc@abc.com', age=15))
try:
    print(Member(user_id='member', email='abc@abc.com', age=12))
except ValidationError as e:
    print(e)

# 강의내용
class Member(BaseModel):
    user_id : str = Field(min_length=4, max_length=12)
    email : EmailStr
    age : int

    @field_validator('age')
    @classmethod
    def check_age(cls, value:int) -> int:
        if value < 14:
            raise ValueError('14세 이상만 가입할 수 있습니다')
        return value

m1 = Member(user_id='abcd', email="qwe@qwe.com", age=20)
print(m1)
try:
    m2 = Member(user_id='asdasdasdasdasdasd', email='asd.asd.com', age=10)
except ValidationError as e:
    print("검증실패 : ", e.error_count(), '개')
    for err in e.errors():
        print(' ', err['loc'], err['type'], err['msg'])