# 필요한 패키지 import
from fastapi import FastAPI, status, Request, Form, HTTPException
from pydantic import BaseModel
from typing import Annotated
from pathlib import Path as FilePath
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

# Model 정의
class Todo(BaseModel):
    id:int | None = None    # form에서 요청시, id 생략가능. TodoForm 따로 확장도 가능
    item:str
    done:bool = False # 문제3

class TodoItem(BaseModel):
    item : str

class TodoItems(BaseModel):
    todos: list[TodoItem]

# DB 기반 역할의 리스트
todo_list = [
    # {"id":1, "item":"환경구축"},
    # {"id":2, "item":"todos api 생성"},
    Todo(id=1, item="item1"),
    Todo(id=2, item="item2")
    ]

# fastapi app 설정
app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory=FilePath(__file__).parent / "templates")

# 경로별 실행
@app.post("/todo", status_code=status.HTTP_201_CREATED)
def add_todo(todo:Annotated[Todo, Form()] , request:Request) -> dict: # Todo 객체 기준 검증  id(int) item(str)   <- 요청 HTTP body json 포멧

    for t in todo_list:
        if t.id == todo.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Todo ID 중복 저장 불가")
    # item 값만 저장된 상태
    # todo.id = len(todo_list) + 1


    # ## 문제1) 번호 겹침 해결
    # 삭제 기능이 생기면 `len(todo_list) + 1` 로 번호를 붙일 때 번호가 겹칩니다.
    # **가장 큰 id + 1** 로 번호를 붙이세요.
    todo.id = max((t.id for t in todo_list), default=0) + 1

    # id 값 셋팅
    todo_list.append(todo)


    # ## 문제2) 새로고침 중복 등록 막기 (PRG 패턴)
    # 할 일을 추가한 뒤 새로고침(F5)을 누르면 같은 할 일이 또 추가됩니다.
    # POST /todo 처리 후 화면을 바로 응답하지 말고 `RedirectResponse("/todo", status_code=303)` 로
    # 목록 화면으로 **이동**시키세요. (Post → Redirect → Get)
    # return templates.TemplateResponse(request, "todo.html", {"todos":todo_list})
    return RedirectResponse(url="/todo", status_code=303)
    # post 요청시, todo로 등록 후 화면을 바로 전달하지 말고 redirect /todo로 처리


# /todo?filter=done / ?filter=todo
@app.get("/todo")
def retrieve_todos(request:Request, filter:str | None = None) -> dict:   # 응답모델과 응답데이터가 모양이 다를때(걸러주기 용도)
    # return {"todos":todo_list} # 기존 todos json 포멧 리턴

    # 문제4 필터링
    if filter == "done":
        result = [todo for todo in todo_list if todo.done]  # 완료한 항목만
    elif filter == "todo":
        result = [todo for todo in todo_list if not todo.done]
    else:
        result = todo_list

    total_count = len(todo_list)
    done_count = len([todo for todo in todo_list if todo.done])
    todo_count = total_count - done_count
    # todo_count = len([todo for todo in todo_list if not todo.done])

    # template 화면으로 연결
    return templates.TemplateResponse(request, "todo.html", {
                                            "todos":result,
                                            "total_count":total_count,
                                            "done_count":done_count,
                                            "todo_count":todo_count})

# ## 문제3) 완료 체크
# - Todo 에 done(bool, 기본 False) 추가
# - 목록의 각 항목에 [완료] 버튼 : `POST /todo/{todo_id}/done` → done 반대로 바꾸고 목록으로 이동
# - 완료된 항목은 취소선(`text-decoration-line-through`)으로 표시

# html view 요청시 get or post
@app.post("/todo/{todo_id}/done")
def patch_todo(todo_id:int) -> dict:
    for todo in todo_list:
        if todo.id == todo_id:
            todo.done = not todo.done   # not(True) -> False    not(False) -> True
            # return  {"message": "Todo status changed.", "todo": todo}
            return RedirectResponse(url="/todo", status_code=303)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 할 일 ID가 없습니다")

# ## 문제4) 삭제
# - 각 항목에 [삭제] 버튼 : `POST /todo/{todo_id}/delete` → 삭제 후 목록으로 이동
# - HTML form 은 GET, POST 만 보낼 수 있어서 DELETE 메서드 대신 POST + /delete 경로를 쓴다

@app.post("/todo/{todo_id}/delete")
def delet_todo(todo_id:int) -> dict:

    for todo in todo_list:
        if todo.id == todo_id:
            todo_list.remove(todo)
            return RedirectResponse(url="/todo", status_code=303)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="해당 ID 없습니다" )

# ## 문제5) 화면 정보
# - 목록 위에 `전체 3개 / 완료 1개 / 남은 일 2개` 표시 (템플릿에서 계산)
# - 쿼리 매개변수 `?filter=done` / `?filter=todo` 로 완료/미완료만 보기 링크
