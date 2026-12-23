# model.py

from pydantic import BaseModel, Field


# Book : id(int), title(str), author(str), price(int, 0 이상), stock(int, 기본값 0)
# BookUpdate : title, author, price, stock (수정할 때 받을 값, 모두 필수)
# /docs 에 보일 예시 데이터를 model_config 로 넣으세요

'''
class Book(BaseModel):
    id:int
    title:str
    author:str
    price:int = Field(ge=0)
    stock:int = Field(default=0)
    model_config = {
        "json_schema_extra":{
            "examples":[
                {"id":1,
                "title":"제목",
                "author":"저자",
                "price":1000,
                "stock":10}
            ]
        }
    }

class BookUpdate(BaseModel):
    title:str
    author:str
    price:int = Field(ge=0)
    stock:int
    model_config = {
        "json_schema_extra":{
            "examples":[
                {"title":"수정할 제목",
                "author":"수정할 저자",
                "price":1000,
                "stock":10}
            ]
        }
    }
'''

# 강의내용
class Book(BaseModel):
    id:int
    title:str
    author:str
    price:int = Field(ge=0)
    stock:int = 0

    model_config = {
        "json_schema_extra":{
            "examples":[
                {
                    "id":1,
                    "title":"title",
                    "author":"author",
                    "price": 10000,
                    "stock": 0
                }
            ]
        }
    }

class BookUpdate(BaseModel):
    title:str
    author:str
    price:int = Field(ge=0)
    stock:int
    
    model_config = {
        "json_schema_extra":{
            "examples":[
                {
                    "title":"title",
                    "author":"author",
                    "price": 10000,
                    "stock": 0
                }
            ]
        }
    }

# ## 문제2) 응답 모델 (model.py)
# - `BookOut` : id, title, author, price (재고 stock 은 응답에서 숨기기)
# - `BookList` : books (BookOut 리스트)
# - 전체 조회, 검색 → `BookList`, 단건 조회 → `BookOut`
# - `BookStats` : count, total_stock, avg_price → 통계 응답 모델

class Bookout(BaseModel):
    id:int
    title:str
    author:str
    price:int = Field(ge=0)

class BookList(BaseModel):
    books:list[Bookout]

class BookStats(BaseModel):
    count:int
    total_stock:int
    avg_price:float