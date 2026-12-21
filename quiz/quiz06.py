'''
[FastAPI 퀴즈6 - todo CRUD 확장]


실행 : uvicorn quiz.quiz06:app --reload
todos 폴더의 todo CRUD 를 참고해서 한 파일로 만드세요.


문제1)
Todo 모델에 done(완료 여부, bool, 기본값 False) 필드를 추가하고
POST /todo, GET /todo, GET /todo/{todo_id} 를 만드세요.


문제2)
POST /todo 에서 이미 같은 id 가 있으면 추가하지 말고
{"message": "Todo with supplied ID already exists."} 를 응답하세요.


문제3)
GET /todo 에 쿼리 매개변수 done(생략 가능)을 추가해서
/todo?done=true 이면 완료된 것만, false 면 완료 안 된 것만 응답하세요.


문제4)
PATCH /todo/{todo_id}/done 요청이 오면 그 todo 의 done 값을 반대로 바꾸세요. (True ↔ False)
응답 : {"message": "Todo status changed.", "todo": 바뀐 todo}


문제5)
id 를 직접 입력하지 않아도 되는 POST /todo/auto 를 만드세요.
바디는 {"item": "..."} 만 받고, id 는 (현재 가장 큰 id + 1) 로 정해서 추가하세요. (목록이 비어있으면 1)
'''

from typing import Optional, Annotated

from fastapi import APIRouter, FastAPI, Path
from pydantic import BaseModel

todo_router = APIRouter()
todo_list: list[Todo] = []

app = FastAPI()
app.include_router(todo_router)

'''
class Todo(BaseModel):
    id:int
    item:str
    done:bool = False


@app.post("/todo")
def add_todo(todo:Todo) -> dict:
    for check in todo_list:
        if check.id == todo.id:
            return {"message": "Todo with supplied ID already exists."}
    todo_list.append(todo)
    return {"message":"todo 저장 성공", "todo":todo}

@app.get("/todo")
def retrieve_todos(done:Optional[bool] = None) -> dict:
    if done == None:
        return {"todos":todo_list}
    result = [todo for todo in todo_list if todo.done == done]
    return {"todos":result}

@app.get("/todo/{todo_id}")
def get_todo(todo_id: int) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            return {"todo":todo}
    return {"message":"일치하는 todo가 없습니다"}

@app.patch("/todo/{todo_id}/done")
def update_todo(todo_id:int) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            todo.done = not todo.done
            return {"message":"Todo status changed.", "todo":todo}
    return {"message":"업데이트실패, 존재하지 않는 ID입니다"}

class TodoItem(BaseModel):
    item: str

@app.post("/todo/auto")
def add_todo_auto(todo_item: TodoItem) -> dict:
    if not todo_list:
        new_id = 1
    else:
        new_id = max(todo.id for todo in todo_list) + 1
    new_todo = Todo(id=new_id, item=todo_item.item)
    todo_list.append(new_todo)
    return {"message": "todo 자동 저장 성공", "todo": new_todo}
'''

# 강의내용
class Todo(BaseModel):
    id: int
    item: str
    done: bool = False # 문제1

class TodoItem(BaseModel):
    item: str       # 문제5

# 문제1) POST /todo, GET /todo, GET /todo/{todo_id} 를 만드세요.

@todo_router.get("/todo")       #문제3 /todo?done=true 이면 완료된 것만, false 면 완료 안 된 것만 응답하세요.
def retrieve_todos(done: bool | None = None) -> dict:
    if done is None:
        return {"todos":todo_list}
    # done 파라미터에 맞는 값을 가진 목록
    result = []
    for todo in todo_list:
        if todo.done == done:
            result.append(todo)
    # result = [todo for todo in todo_list if todo.done == done]
    return {"todos":result}

@todo_router.get("/todo/{todo_id}")
def get_todo(todo_id: Annotated[int, Path(title="todo 조회시 식별자 id")]) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            return {"todo":todo}
    return {"message":"일치하는 todo가 없습니다"}

@todo_router.post("/todo")
def add_todo(todo:Todo) -> dict:
    # 같은 아이디가 있으면
    for item in todo_list:      # 문제2
        if item.id == todo.id:
            return {"message": "Todo with supplied ID already exists."}
    todo_list.append(todo)
    return {"message":"todo 저장 성공"}

# 문제4)
# PATCH /todo/{todo_id}/done 요청이 오면 그 todo 의 done 값을 반대로 바꾸세요. (True ↔ False)
# 응답 : {"message": "Todo status changed.", "todo": 바뀐 todo}

@todo_router.patch("/todo/{todo_id}/done")
def patch_todo(todo_id:int) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            todo.done = not todo.done   # not(True) -> False    not(False) -> True
            # if todo.done == True:
            #     todo.done = False
            # else:
            #     todo.done = True
            return  {"message": "Todo status changed.", "todo": todo}
    return {"message":"업데이트실패, 존재하지 않는 ID입니다"}

# 문제5)
# id 를 직접 입력하지 않아도 되는 POST /todo/auto 를 만드세요.
# 바디는 {"item": "..."} 만 받고, id 는 (현재 가장 큰 id + 1) 로 정해서 추가하세요. (목록이 비어있으면 1)

@todo_router.post("/todo/auto")
def add_todo_auto(todo:TodoItem):
    if todo_list:   #list에 데이터가 있으면
        save_id = max(item.id for item in todo_list) + 1
    else:
        save_id = 1
    save_todo = Todo(id=save_id, item=todo.item) #done = False
    todo_list.append(save_todo)
    return {"message":"todo 저장 성공"}
