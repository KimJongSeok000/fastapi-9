# pydantic 모델

# pydantic : 타입 힌트로 데이터 모양을 정의한 것에 맞춰 자동으로 검사 및 변환하는 라이브러리
#           FastAPI 자체적으로 요청 바디 검증과 응답에 pydantic 모델을 활용

from pydantic import BaseModel

# 1. 모델 정의 : BaseModel 상속. 클래스 속성에 타입힌트 작성.

class Todo(BaseModel):
    id:int
    item:str

# 2. 객체 만들기
todo1 = Todo(id=1, item='공부')
print(todo1)
print(todo1.id, todo1.item)

# 3. 딕셔너리로 선언해서 만들기
data2 = {'id':2, 'item':'낮잠'}
print(data2)
# print(**data2)    - **언패킹 {'id':2, 'item':'낮잠'} -> id=2 item='낮잠'
todo2 = Todo(**data2)
print(todo2)

# 4. 자동 형변환 : 바꿀 수 있으면 타입에 맞게 변환
todo3 = Todo(id="3", item='밥먹기') # int 타입 위치에 문자열 "3"
print(todo3)
print(todo3.id)
print(type(todo3.id))

# 5. 검증 실패 : 필수 매개변수가 없거나 값(타입)이 잘못되거나 등 요청이 잘못된 케이스
#   FastAPI 요청에서 검증 실패 -> 422 응답코드로 응답진행
# todo4 = Todo(id="abc", item="휴식") # 검증 실패 -> ValidationError 발생
# print(todo4)

from pydantic import ValidationError

try:
    todo4 = Todo(id="abc", item="휴식")
# except Exception:
except ValidationError as e :
    print("검증실패 : ", e.error_count(), '개')
    for err in e.errors():
        print(' ', err['loc'], err['type'], err['msg'])

try:
    todo4 = Todo(id=4) # item 매개변수 누락
except ValidationError as e :
    print("검증실패 : ", e.error_count(), '개')
    for err in e.errors():
        print(' ', err['loc'], err['type'], err['msg'])

# 6. 기본값, 선택값(옵션)

from typing import Optional

class User(BaseModel):
    name:str
    age:int = 0     # 기본값 -> 생략가능
    email:Optional[str] = None  # 없으면 기본값 None
    hobbies: list[str] = []

# pydantic 에서 Optional 주의사항
# email:str                     -> 필수. None 불가
# email:Optional[str]           -> 필수. None 가능
# email:Optional[str] = None    -> 선택(매개변수 안넘기면 None). None 가능
# email: str | None = None      -> 선택(매개변수 안넘기면 None). None 가능

user1 = User(name='이름1')
print(user1)
user2 = User(name='이름2', age=10, email="abc@abc.com", hobbies=["독서", "공부", "명상"])
print(user2)

# 7. 모델 -> dict, JSON
user3 = User(name="이름3", age=40)
print(user3.model_dump()) # dict 형태로 변환
print(user3.model_dump(exclude_unset=True)) # exclude_unset : 셋팅하지 않은것을 변환할 것인가
print(user3.model_dump_json()) # JSON 포맷 문자열로 변환
print('-' * 20)
print(user3.model_dump_json(exclude_unset=True)) # JSON 포맷으로도 해당 함수 작동
user4 = User(name="이름4", age=44, email=None)
print(user4.model_dump_json(exclude_unset=True)) # None을 직접 셋팅시 셋팅한 것으로 취급한다

# 8. JSON 문자열 -> 모델        JSON 포맷 정석은 ""를 사용
data5 = '{"name":"이름5", "age":32}'
user5 = User.model_validate_json(data5)
print(user5)

data6 = '{"name":"이름6", "age":32, "email":"qwe@qwe.com", "hobbies":["독서", "명상"]}'
user6 = User.model_validate_json(data6)
print(user6)

# 9. 값 수정, 복사
user6.age = 34
print(user6)
user6.age = "abc"
print(user6)

user7 = user6
user6.age = 33
print(user6, user7)

user8 = user6.model_copy() # 복사(새 객체로)
user8.age = 11
print(user6, user8)

user9 = user6.model_copy(update={'name':'이름9'}) # 복사는 됬지만 내부의 참조타입 변수의 깊은복사까지는 안됨
print(user9)

user9.hobbies.append('낚시')
print(user6) # 낚시가 같이 추가됨.
print(user9)

user10 = user9.model_copy(deep=True) # 깊은복사
user10.hobbies.append('등산')
print(user9)
print(user10) # 10에만 등산 추가됨

# 10. 모델의 스키마 확인
print(Todo.model_json_schema())
'''
{'properties':
    {'id': {'title': 'Id', 'type': 'integer'},
    'item': {'title': 'Item', 'type': 'string'}
    },
    'required': ['id', 'item'],
    'title': 'Todo',
    'type': 'object'}
'''