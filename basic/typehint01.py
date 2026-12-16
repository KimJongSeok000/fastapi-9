# 타입힌트
# FastAPI는 함수에 등록된 "타입 힌트"를 보고 입력값 검사/변환 수행, 문서에 반영

print('typehint01.py')

# 1. 타입힌트 : 변수/매개변수/반환값(return) 자료형을 적어두기
# > 파이썬 입장
#   실행할때 타입힌트를 검사하지 않는다.
# > FastAPI / pydantic 입장
#   작성한 타입을 기반으로 검증 수행

# name = '나이름'
name: str = '나이름'
age: int = 25
height: float = 175.6
is_student: bool = True

print(name, age, height, is_student)

age2: int = '스물일곱살' # 오류가 발생하지 않고 실행됨(파이선기준)
print(age2)

# 2. 함수의 타입 힌트   매개변수 타입, 반환(return) 타입
def add (a:int, b:int) -> int:
    return a + b

print(add(10,20))

# def greet(name, times = 1) default 값 설정

def greet(name:str, times:int = 1) -> str:  # 타입과 기본값
    return('안녕~' + name + ' ') * times
print(greet('이름', 3))

# 3. 컬렉션 타입 : list, dict, tuple, set

scores:list[int] = [90, 95, 74]
person:dict[str, str] = {'nmae':'나이름', 'city':'부산'}
        # key, value
point:tuple[int, int] = (3, 4)
# tuple[int] : int들이 모인 튜플이 아니라 int값이 하나만 있는 튜플로 인식
tag:set[str] = {'python', 'fastapi'}

def average(nums:list[float]) ->float:
    return sum(nums) / len(nums)

print(average([50, 66.5, 70]))

# 4. Optional : 값이 없을 수 있다 (None)
from typing import Optional

# def find_user(user_id:int) -> Optional[str]:
def find_user(user_id:int) -> str | None :      # 파이썬 3.10버전 이상에서 가능
    users = {1:'나이름', 2:'다이름'}
    return users.get(user_id) # dict에서 key값으로 찾기 .get -> 없으면 none

print(find_user(1))
print(find_user(2))
print(find_user(3)) # none

nickname : str | None = None

def greet2(name:str, nickname:str | None = None):
    if nickname is None:
        print(name, ' 안녕하세요')
    else:
        print(name, ' 안녕하세요', nickname)

print(greet2('abc'))
print(greet2('abc', 'nick'))

# 5. Union : 여러 타입 후보들 중 하나   Union[int, str]     int | str
from typing import Union
def to_text(value : Union[int, float, str]) -> str:
    return str(value)

print(to_text(123), to_text(12.456), to_text("aaadf"), to_text(True))
# to_text(True)가 실행은 되지만 힌트로 준 타입에 bool은 없다

# 6. 타입 힌트의 타입으로 클래스도 사용가능

class Todo:
    def __init__(self, id, item):
        self.id = id
        self.item = item

def show(todo:Todo) -> None:
    print(todo.id, todo.item)

td1 = Todo(1, '커피')
show(td1)

show(Todo(2, '콜라'))

# 7. 데코레이터
#   함수를 받아서 기능을 붙이거나 어딘가에 등록하는 함수. @이름 형식으로 사용

def log(func):
    def wrapper(*args, **kwargs):
        print('[시작]')
        result = func(*args, **kwargs)
        print('[끝]')
        return result
    return wrapper

@log        # log(say_hello)
def say_hello(name:str):
    print("hello~", name)

say_hello('나나')

@log
def say_bye(name:str):
    print("bye~", name)

say_bye('다다')

# 8. FastAPI에서 @app.get("/")      경로에 함수를 등록하는 데코레이터
#   작동을 흉내낸 예시

class Miniapp:
    def __init__(self):
        self.routes = {}    # 경로  {"/hello", hello함수}
    def get(self, path:str):
        def decorator(func):
            self.routes[path] = func    # path(경로)에 함수를 등록
            return func
        return decorator
    def request(self, path:str):    # 해당 경로로 요청이 들어왔을때
        if path in self.routes:
            return self.routes[path]()
        return {'detail' : 'Not Found'}

app = Miniapp()

@app.get("/")
def index():
    return {'message' : 'hello index'}

@app.get("/about")
def about():
    return {'message' : 'about page', 'path' : 'about'}

print(app.routes)
print(app.request("/"))
print(app.request("/about"))
print(app.request("/None"))

# 브라우저가 특정 주소로 접속 -> uvicorn(서버)에서 요청 수령 -> FastAPI app으로 전달
# -> 내부적으로 요청 경로별 실행할 함수를 호출
#     (등록된 경로 + 등록된 함수 찾기) -> 매개변수 준비(정리) -> 함수 호출 -> 결과값 반환




