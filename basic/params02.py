# 쿼리 매개변수

# 퀴리스트링    /event?action=get?id=1
# 경로 마지막에 ? 키_값&키_값

# 경로에 {이름}이 없는 경우에 쿼리 매개변수로 인식
# GET방식으로 조회하는 경우 많이 사용

from typing import Annotated
from fastapi import FastAPI, Query

app = FastAPI()

todo_list = [
    {"id":1, "item":"공부하기", "done":True},
    {"id":2, "item":"밥먹기", "done":False},
    {"id":3, "item":"커피마시기", "done":False},
    {"id":4, "item":"낮잠자기", "done":False}
    ]

# 1. 쿼리 매개변수 : 기본값 없으면 필수
# @app.get("/search/{keyword}")     /search/cup
@app.get("/search")     # /search?keyword=cup
def search(keyword : str) -> dict:
    result = [todo for todo in todo_list if keyword in todo["item"]]
    return {"keyword":keyword, "result":result}

# 2. 기본값이 존재하면 생략가능
@app.get("/todo")   # /todo?skip=1&limit=3  /todo   /todo?skip=1
def retrieve_todos(skip:int = 0, limit:int = 10) -> dict:
    return {"todos":todo_list[skip:skip + limit]}

# list[1:5]
# list[5:]
# todo_list[5:5+10] -> [5:15]

# 3. 값이 있을때만 필터
@app.get("/filter")
def filter_todos(done:bool|None=None) ->dict:
    if done is None:
        return {"todos":todo_list}
    result = [todo for todo in todo_list if todo["done"] == done]
    return {"todos":result}

# 4. 경로 매개변수 + 쿼리 매개변수 같이 쓰기
@app.get("/todo/{todo_id}")
def get_todo(todo_id:int, detail:bool = False) -> dict:
    for todo in todo_list:
        if todo["id"] == todo_id:
            if detail:
                return {"todo":todo}
            return {"item":todo["item"]}
    return {"message":"해당 ID값이 없습니다"}

# http://127.0.0.1:8000/todo/3
# http://127.0.0.1:8000/todo/3?detail=true

# 5. Query 검증 조건, 문서 설명

# /products?name=키보드&min_price=10000
@app.get("/products")
def products(
    name:Annotated[str, Query(min_length=2, max_length=20, description="상품 이름")],
    min_price:Annotated[int, Query(ge=0)] = 0
    )-> dict:
    return {"name":name, "min_price":min_price}

# 6. 같은 이름으로 여러개 받기 -> list
# http://127.0.0.1:8000/tags?tag=keyboad&tag=abc&tag-coffee
@app.get("/tags")
def tags(tag:Annotated[list[str], Query()] = []) -> dict: # 쿼리 매개변수로 받아오는 것으로 인식
# def tags(tag:list[str] = []) -> dict: # request body에 담겨오는 매개변수로 인식하여 작동하지 않음
    return {"tags":tag}

# 7. 매개변수 이름 지정
# http://127.0.0.1:8000/alias?item-name=노트북
@app.get("/alias")
def alias(
    item_name: Annotated[str, Query(alias="item-name")],
    item: Annotated[str, Query(alias="abc")]
    ) -> dict:
    return {"item_name":item_name, "item":item}