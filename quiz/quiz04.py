
'''
[FastAPI 퀴즈4 - 경로/쿼리 매개변수]


실행 : uvicorn quiz.quiz04:app --reload


아래 students 리스트를 사용합니다.


문제1)
GET /students  : 전체 학생 목록을 응답하세요.
쿼리 매개변수 grade(학년, 생략 가능)가 있으면 그 학년 학생만 응답하세요.
  /students?grade=2


문제2)
GET /students/{student_id}  : 번호가 같은 학생 한 명을 응답하세요.
없으면 {"message": "학생이 없습니다"} 를 응답하세요.
student_id 는 1 이상만 허용하세요. (Path 검증)


문제3)
GET /students/search/name  : 쿼리 매개변수 keyword(2글자 이상, 필수)가
이름에 들어있는 학생 목록을 응답하세요.
  /students/search/name?keyword=김민


문제4)
GET /students/top/{count}  : 점수가 높은 순서로 count 명을 응답하세요.
쿼리 매개변수 reverse=true 를 주면 점수가 낮은 순서로 응답하세요.
  /students/top/3   /students/top/2?reverse=true


문제5)
GET /calc/{op}  : op 는 add, sub, mul, div 중 하나(Enum)이고,
쿼리 매개변수 a, b(실수)를 계산한 결과를 응답하세요.
  /calc/add?a=3&b=5  → {"op": "add", "a": 3.0, "b": 5.0, "result": 8.0}
div 에서 b 가 0 이면 {"message": "0으로 나눌 수 없습니다"}
'''

from enum import Enum
from typing import Annotated, Optional
from fastapi import FastAPI, Path, Query

app = FastAPI()

students = [
    {"id": 1, "name": "김민수", "grade": 1, "score": 88},
    {"id": 2, "name": "이영희", "grade": 2, "score": 95},
    {"id": 3, "name": "박철수", "grade": 2, "score": 72},
    {"id": 4, "name": "김민지", "grade": 3, "score": 91},
    {"id": 5, "name": "최지훈", "grade": 1, "score": 65},
]

# 문제1)
# GET /students  : 전체 학생 목록을 응답하세요.
# 쿼리 매개변수 grade(학년, 생략 가능)가 있으면 그 학년 학생만 응답하세요.
#   /students?grade=2

@app.get("/students")
def get_students(grade:int|None = None):
    if grade is not None:
        return [student for student in students if student["grade"] == grade]
    return students

# 강의내용
@app.get("/students")
def get_students(grade: int | None = None) -> dict:
    # grade 생략? -> 전체 students
    if grade in None:
        return {"students":students}
    # grdae = 2 -> 2학년만 조회
    result = [s for s in students if s["grade"] == grade]
    return {"students":result}
    # result =[]
    # for s in students:
    #     if s["grade"] == grade:
    #         result.append(s)
# def get_students() -> list:
#     return students



# 문제2)
# GET /students/{student_id}  : 번호가 같은 학생 한 명을 응답하세요.
# 없으면 {"message": "학생이 없습니다"} 를 응답하세요.
# student_id 는 1 이상만 허용하세요. (Path 검증)

@app.get("/students/{student_id}")
def get_student_id(student_id:int = Path(ge=1)):
    for student in students:
        if student["id"] == student_id:
            return student
    return {"message": "학생이 없습니다"}

# 강의내용
# get_student   find_student    search_student  getStudentById  findStudentByStudentId
@app.get("/students/{student_id}")
def get_student(student_id:Annotated[int, Path(ge=1)]) -> dict :
    # id와 동일한 학생 찾기
    for s in students:
        if s["id"] == student_id:
            return s
    return {"message": "학생이 없습니다"} # dict 형태로 반환



# 문제3)
# GET /students/search/name  : 쿼리 매개변수 keyword(2글자 이상, 필수)가
# 이름에 들어있는 학생 목록을 응답하세요.
#   /students/search/name?keyword=김민

@app.get("/students/search/name")
def get_students_search(keyword:str = Query(min_length=2)):
    return [student for student in students if keyword in student["name"]]

# 강의내용
@app.get("/students/search/name")
def search_students(keyword:Annotated[str, Query(min_length=2)]) -> dict :
    result = [ s for s in students if keyword in s["name"]]
    return {"keyword":keyword, "result":result} # dict 형태로 반환



# 문제4)
# GET /students/top/{count}  : 점수가 높은 순서로 count 명을 응답하세요.
# 쿼리 매개변수 reverse=true 를 주면 점수가 낮은 순서로 응답하세요.
#   /students/top/3   /students/top/2?reverse=true

@app.get("/students/top/{count}")
def get_student_top_count(count:int = Path(ge=1), reverse:bool=False):
    sorted_student = sorted(students, key=lambda x:x["score"], reverse = not reverse)
    return sorted_student[:count]

# 강의내용
# reverse=true -> 오름차순 (낮은 -> 높은)
# reverse=false -> 내림차순 (높은 -> 낮은)
@app.get("/students/top/{count}")
def top_students(count:int, reverse: bool = False) -> dict:
    # 매개변수 reverse : true 오름차순
    # 매개변수 reverse : false 내림차순
    result = sorted(students, key=lambda s:s["score"], reverse = not reverse)
    return {"result":result[:count]}



# 문제5)
# GET /calc/{op}  : op 는 add, sub, mul, div 중 하나(Enum)이고,
# 쿼리 매개변수 a, b(실수)를 계산한 결과를 응답하세요.
#   /calc/add?a=3&b=5  → {"op": "add", "a": 3.0, "b": 5.0, "result": 8.0}
# div 에서 b 가 0 이면 {"message": "0으로 나눌 수 없습니다"}

class Operation(str, Enum):
    add = "add" 
    sub = "sub"
    mul = "mul"
    div = "div"

@app.get("/calc/{op}")
def calculate(op:Operation, a:float, b:float):
    if op == Operation.add:
        result = a + b
    elif op == Operation.sub:
        result = a - b
    elif op == Operation.mul:
        result = a * b
    elif op == Operation.div:
        if b == 0:
            return {"message": "0으로 나눌 수 없습니다"}
        result = a / b
    return {"op":op, "a":a, "b":b, "result":result}

# 강의내용
class Op(str, Enum):
    add = "add" 
    sub = "sub"
    mul = "mul"
    div = "div"

@app.get("/calc/{op}")
def calc(op:Op, a:float, b:float) -> dict:
    if op == Op.add:
        result = a + b
    elif op == Op.sub:
        result = a - b
    elif op == Op.mul:
        result = a * b
    else: # op == Op.div:
        if b == 0:
            return {"message": "0으로 나눌 수 없습니다"}
        result = a / b
    return {"op":op, "a":a, "b":b, "result":result}
