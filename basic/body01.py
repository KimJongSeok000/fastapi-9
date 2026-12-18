
# request body
from typing import Annotated
from fastapi import FastAPI, Body
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name:str
    price:int

class User(BaseModel):
    username:str

# 1. 바디(모델) + 경로 매개변수 + 쿼리 매개변수
#   PUT /items/3?notify=true    body {"name":"팬", "price":1000}

@app.put("/items/{item_id}")
# def update_item(item_id:int, body:Annotated[str, Body()], notify:bool = False) -> dict:
def update_item(item_id:int, item:Item, notify:bool = False) -> dict:
    print(item_id)
    # print(body)
    print(item)
    print(notify)
    # return {"massege":"hi"}
    return {"item_id":item_id, "item":item, "notify":notify}

# 2. 요청 body에 모델이 2개면
@app.post("/orders")        # body {"item":{"name":"팬", "price":1000}, "user":{"username":"abc"}}
def create_order(item:Item, user:User) -> dict:
    return {"item":item, "user":user}

# 3. 모델없이 바디값 그대로 받기
@app.post("/cart")      # {"item":{"name":"팬", "price":1000}, "quantity":3}
def add_cart(item:Item, quantity:Annotated[int, Body(ge=0)]) -> dict:
    return {"item":item, "quantity":quantity, "total":item.price * quantity}

# 4. 모델 하나 body에 감싸서 요청받기
    # {"item":{"name":"팬", "price":1000}}
@app.post("/wrap")
def wrap(item:Annotated[Item, Body(embed=True)]) -> dict: # embed : 내부에 같이 끼워진(포함된), 내장형
    return {"item":item}

# 5. 바디 수신 수신 데이터 사용
@app.post("/item")
def create_item(item:Item) -> dict:
    print(item) # clss 타입(모델)
    print(item.name)
    print(item.price)

    # class 모델 -> dict
    data = item.model_dump()
    print(data)
    data["price_with_tax"] = item.price * 1.1
    print(data)
    return data
    # json 응답     객체.model_dump_json() - FastAPI는 자동으로 json 변환
    # return {"item":item}







