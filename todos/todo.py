
# todo 라우트 모음
# APIRouter : 경로를 기능별 파일로 구분해서 등록하기 위한 객체

# import pathlib    - 크게 import후
# pathlib.Path      - 상속클래스 사용
from pathlib import Path as FilePath    # 별칭
from fastapi import APIRouter, Path, status, HTTPException, Request, Form
from model import Todo, TodoItem, TodoItems, TodoSingleItem, Message
from typing import Annotated

from fastapi.templating import Jinja2Templates

todo_router = APIRouter()

templates = Jinja2Templates(directory=FilePath(__file__).parent / "templates")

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
@todo_router.get("/todo", response_model=TodoItems)
def retrieve_todos(request:Request) -> dict:   # 응답모델과 응답데이터가 모양이 다를때(걸러주기 용도)
    # return {"todos":todo_list} # 기존 todos json 포멧 리턴

    # template 화면으로 연결
    return templates.TemplateResponse(request, "todo.html", {"todos":todo_list})

# response_model=TodoItems  반환(응답)하는 데이터를 Todoitems 모양으로 한번 걸러서 응답
# todo_list에는 Todo 저장상태. Todo(id,item) -> 응답 Todoitems 모양으로 TodoItem(item) 값만 응답

# 응답 모델을 함수의 반환 타입으로 작성 가능
# def retrieve_todos_model() -> TodoItems:

# response_model 옵션
#  - response_model_exclude={"id"}      : 특정 필드 빼기
#  - response_model_exclude_unset=True  : 직접 값을 넣어서 세팅하지 않은 필드는 제외

@todo_router.get("/todo/model", response_model=TodoItems)
def retrieve_todos_model() -> TodoItems:    # 응답하려는 데이터와 응답하려는 모양(객체)이 같을 때

    # TodoItems(todos : list[Todoitem])
    # todo_list : list[Todo]
    #    Todo       ->   TodoItem
    # (id, item)          (item)
    items = [TodoItem(item=todo.item) for todo in todo_list]
    return TodoItems(todos=items)

# 단건조회 : GET /todo/1
# 식별자 기준으로 조회
# @todo_router.get("/todo/{todo_id}", response_model=Todo, response_model_exclude={"id"})
# @todo_router.get("/todo/{todo_id}", response_model=Todo)
# @todo_router.get("/todo/{todo_id}", response_model=TodoSingleItem | Message)
@todo_router.get("/todo/{todo_id}")
def get_todo(request:Request, todo_id: Annotated[int, Path(title="todo 조회시 식별자 id")]) -> dict:
    # todo_id와 같은 id를 가진 todo return

    for todo in todo_list:
        if todo.id == todo_id:      # model 객체 타입인 경우
        # if todo["id"] == todo_id: # dict 타입인 경우
            # return {"todo":todo}
            # return todo     # Todo 모양 그대로 return. response_model의 형식 그대로.
            # return {"todo":todo}
            return templates.TemplateResponse(request, "todo.html", {"todo":todo}) # 화면 연결로 변경
    
    # 1) raise HTTPException... -> FastAPI HTTP 응답
    # 2) return JSONResponse(직접 만들어서) -> FastAPI 응답으로 전송해줌
    # 3) 여러 모델을 후보로 등록
    # return {"message":"일치하는 todo가 없습니다"}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 ID 없습니다"
    )

# 생성 성공 후 응답 -> 상태코드 201 Created
@todo_router.post("/todo", status_code=status.HTTP_201_CREATED)
# def add_todo(todo:dict) -> dict:
def add_todo(todo:Annotated[Todo, Form()] , request:Request) -> dict: # Todo 객체 기준 검증  id(int) item(str)   <- 요청 HTTP body json 포멧

    # 화면의 form으로부터 POST /todo 요청 -> BODY form 데이터
    # Form 요청 응답 받기 Annotated[Todo, Form()]

    # 같은 id 존재시 저장 불가 -> 409 Conflict
    for t in todo_list:
        if t.id == todo.id:
            # return {"message":"todo 아이디 중복 저장 실패"}
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Todo ID 중복 저장 불가"
                )
    # item 값만 저장된 상태
    todo.id = len(todo_list) + 1
    # id 값 셋팅
    todo_list.append(todo)
    # return {"message":"todo 저장 성공"}
    return templates.TemplateResponse(request, "todo.html", {"todos":todo_list})

# 요청 바디 (HTTP 요청 request header/body)
# 매개변수 선언 pydantic 모델 타입(BaseModel) -> 요청 바디(JSON) 텍스트를 읽어서 자동 변환
# 기본타입(int, str) -> 경로변수(이름) -> 경로에 없으면? -> 쿼리 매개변수 ?키=값
# 기본타입 str -> request body 받는 경우 Annotated[str, Body()]

# 수장 (update)
# PUT /todo/1   body {"item":"바꿀아이템"}
@todo_router.put("/todo/{todo_id}")
def update_todo(todo_data:TodoItem, todo_id:int) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            todo.item = todo_data.item
            return {"message":"todo 업데이트 성공"}
    # return {"massage":"업데이트실패, 존재하지 않는 ID입니다."}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 ID 없습니다"
    )

# 삭제 (delete)
# DELETE /todo.1    id 1번을 찾아서 삭제    body 없음
@todo_router.delete("/todo/{todo_id}")
def delet_todo(todo_id:int) -> dict:
    # for index in range(len(todo_list)): # 3 -> 0 1 2
    #     if todo_list[index].id == todo_id:
    #         todo_list.pop(index) # 해당 index 위치의 값을 삭제
    #         return {"message":"삭제되었습니다."}
    for todo in todo_list:
        if todo.id == todo_id:
            todo_list.remove(todo)
            return {"message":"삭제되었습니다."}
    # return {"message":"삭제 실패. 존재하지 않는 id입니다."}
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="해당 ID 없습니다"
    )

# 전체삭제
# DELETE /todo
@todo_router.delete("/todo")
def delete_all() -> dict:
    todo_list.clear()
    return {"message":"전체 삭제되었습니다."}

'''
# todo CRUD

POST    /todo               생성(create) 바디 Todo 모델 객체
GET     /todo               전체 조회(read)
GET     /todo/{todo_id}     단건조회(read) (id에 일치하는 todo)
PUT     /todo/{todo_id}     수정(update) 바디 TodoItem (변경할 item 값)
DELETE  /todo/{todo_id}     삭제(delete) (id에 일치하는 todo)
DELETE  /todo               전체삭제(delete)
'''

# 응답 수정
# 생성 성공 -> 201, 생성시 중복 id -> 409
# 조회/수정/삭제 id가 없으면 -> 404

# raise 통해 HTTPException 발생
# -> FastAPI -> {"detail":"..."} 설정한 상태 코드와 함께 응답
# 함수 내부에서 발생시 바로 응답


