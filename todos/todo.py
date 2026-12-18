
# todo 라우트 모음
# APIRouter : 경로를 기능별 파일로 구분해서 등록하기 위한 객체

from fastapi import APIRouter, Path
from model import Todo
from typing import Annotated

todo_router = APIRouter()

# list dict
# db 대용 변수로 활용
todo_list = [
    # {"id":1, "item":"환경구축"},
    # {"id":2, "item":"todos api 생성"},
    Todo(id=1, item="item1"),
    Todo(id=2, item="item2")
    ]

# 전체조회 : GET /todo
# return : todo 전체 목록
@todo_router.get("/todo")
def retrieve_todos() -> dict:
    return {"todos":todo_list}

# 단건조회 : GET /todo/1
# 식별자 기준으로 조회
@todo_router.get("/todo/{todo_id}")
def get_todo(todo_id: Annotated[int, Path(title="todo 조회시 식별자 id")]) -> dict:
    # todo_id와 같은 id를 가진 todo return
    for todo in todo_list:
        if todo.id == todo_id:      # model 객체 타입인 경우
        # if todo["id"] == todo_id: # dict 타입인 경우
            return {"todo":todo}
    return {"message":"일치하는 todo가 없습니다"}


@todo_router.post("/todo")
# def add_todo(todo:dict) -> dict:
def add_todo(todo:Todo) -> dict: # Todo 객체 기준 검증  id(int) item(str)   <- 요청 HTTP body json 포멧
    todo_list.append(todo)
    return {"message":"todo 저장 성공"}

# 요청 바디 (HTTP 요청 request header/body)
# 매개변수 선언 pydantic 모델 타입(BaseModel) -> 요청 바디(JSON) 텍스트를 읽어서 자동 변환
# 기본타입(int, str) -> 경로변수(이름) -> 경로에 없으면? -> 쿼리 매개변수 ?키=값
# 기본타입 str -> request body 받는 경우 Annotated[str, Body()]

