
# 경로 매개변수

# URL에 포함된 값   /todo/1 /food/fd001

# 경로에 {이름} 표시 -> 동일한 이름으로 매개변수
# 각 데이터는 변수의 타입 힌트대로 자동 변환/검증

# fastapi-9 폴더 기준 uvicorn basic.params01:app --reload

from fastapi import FastAPI, Path
from typing import Annotated
from enum import Enum

app = FastAPI()

todo_list = [
    {"id":1, "item":"공부하기"},
    {"id":2, "item":"밥먹기"}
    ]

# 1. 기본 경로 포함

@app.get("/todo/{todo_id}")
def get_single_todo(todo_id:int) -> dict:
    # 1 2
    for todo in todo_list:
        if todo["id"] == todo_id:
            return {"todo":todo}
    return {"message":"해당 id의 데이터가 없습니다"}
# /todo/abc 숫자(int) 타입이 아닌 값 전달시 -> 422 응답코드 발생

# 2. 문자열 경로 매개변수, 여러개
@app.get("/users/{user_id}/posts/{post_id}")    # /users/abc/posts/51
def get_post(user_id:str, post_id:int) -> dict:
    return {"user_id":user_id, "post_id":post_id}

# 3. 경로 등록 시 순서 주의 (고정 경로 먼저 등록)
@app.get("/items/me")
def my_item() -> dict:
    return {"item":"me아이템"}

@app.get("/items/{item_id}")
def get_item(item_id:int) -> dict:
    return {"item":item_id}

# 4. Path 요청 경로의 검증, 문서 설명
@app.get("/products/{product_id}")
# def get_product(product_id:int) -> dict:
def get_product(product_id:Annotated[int, Path(title="상품번호", description="1 ~ 1000 범위내", ge=1, le=1000)]) -> dict:
    return {"product_id":product_id}

# 5. 정해진 값들 중에서만 허용 Enum
class Category(str, Enum):
    book = "book"
    food = "food"
    toy = "toy"

@app.get('/category/{category}')
def get_category(category:Category) -> dict:
    if category == Category.book:
        return {"category":category, "message":"도서코너"}
    # Category.food
    # Category.toy
    return {"category":category, "massge":"그 외 코너"}

# 6. 파일 경로처럼 "/" 경로 표사 택스트가 포함된 경우 (이름:path)
@app.get("/files/{file_path:path}")
def read_file(file_path:str) -> dict:
    return {"file_path":file_path}

