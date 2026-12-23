# book.py

# 문제2) book.py - APIRouter (book_router)
# 메서드	경로	기능
# POST	/books	도서 추가 (같은 id 가 있으면 추가하지 않고 메시지)
# GET	/books	전체 조회. 쿼리 매개변수 author(생략 가능)가 있으면 저자가 같은 책만
# GET	/books/{book_id}	단건 조회
# PUT	/books/{book_id}	수정
# DELETE	/books/{book_id}	삭제

from fastapi import APIRouter, Query, status, HTTPException, Request
from model import Book, BookUpdate, BookList, Bookout, BookStats
from typing import Annotated
from fastapi.responses import JSONResponse

book_router = APIRouter()
# book_router = APIRouter(prefix="/api", tags=["도서"]) # 문제 5 - book.py에서도 등록가능

# book_list:list[Book] = []
book_list : list[Book] = [
    Book(id=1, title="파이썬코딩", author="누구", price=30000, stock=5),
    Book(id=2, title="파이썬 FastAPI", author="누구2", price=35000, stock=5),
    Book(id=3, title="Database 이해", author="누구3", price=55000, stock=10)
]


# POST	/books	도서 추가 (같은 id 가 있으면 추가하지 않고 메시지)

# 강의내용
@book_router.post("/books", status_code=status.HTTP_201_CREATED)
def add_book(book : Book) -> dict:
    for item in book_list:
        if item.id == book.id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="book 등록불가 id중복")
                # return {"message": "book 등록불가 id중복"}
    book_list.append(book)
    return {"message":"저장성공"}

# - 전체 조회, 검색 → `BookList`, 단건 조회 → `BookOut`

# GET	/books	전체 조회. 쿼리 매개변수 author(생략 가능)가 있으면 저자가 같은 책만

# 강의내용
@book_router.get("/books", response_model=BookList) # BookList 추가
def get_books(author:str | None = None) -> dict:
    if author is None:
        return {"books":book_list}
    
    result = [b for b in book_list if b.author == author]
    return {"books":result}

# GET	/books/{book_id}	단건 조회
'''
# 강의내용
@book_router.get("/books/{book_id}")
def get_books(book_id:int) -> dict:
    for item in book_list:
        if item.id == book_id:
            return {"book":item}
    return {"message":"해당 ID book이 업습니다"}
이후 코드 문제로 아래로 이동
'''

# PUT	/books/{book_id}	수정

# 강의내용
@book_router.put("/books/{book_id}")
def update_book(book_id:int, book_data:BookUpdate) -> dict:
    book = find_book(book_id) # 못찾으면 내부에서 알아서 raise 404
    # for item in book_list:
    #     if item.id == book_id:
    # item 수정하는 대상
    book.title = book_data.title
    book.author = book_data.author
    book.price = book_data.price
    book.stock = book_data.stock
    return {"message":"수정 완료"}
    # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 ID book이 없습니다")
    #  - find_book 함수로처리됨
    # return {"message":"해당 ID book이 없습니다"}

# DELETE	/books/{book_id}	삭제

# 강의내용
@book_router.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id:int):
    book = find_book(book_id)
    book_list.remove(book)
    # for book in book_list:
    #     if book.id == book_id:
    #         book_list.remove(book)
    #         return {"message":"삭제 완료"}
    # raise HTTPException(
    #     status_code=status.HTTP_404_NOT_FOUND,
    #     detail="해당 ID book이 없습니다")



# 문제3)
# GET /books/search?keyword=파이썬 : 제목에 keyword 가 들어간 책 목록 (keyword 는 1글자 이상 필수)
# ※ /books/{book_id} 보다 먼저 등록해야 하는 이유를 주석으로 적으세요

# 강의내용
# 등록한 순서대로 우선순위를 가지고 작동함
# search라는 텍스트가 /books/{book_id} 경로중 {book_id}위치로 인식되어 작동함
# -> 수신 매개변수 타입은 int인데 str 텍스트가 전달된 것으로 인식되어 오류발생

@book_router.get("/books/search", response_model=BookList)
def search_book(keyword:Annotated[str, Query(min_length=1)]) -> dict:
    result = [book for book in book_list if keyword in book.title]
    return {"books":result, "keyword":keyword}
# 해당 코드를 단건조회 보다 위에 작성함


# 문제4)
# GET /books/stats : 전체 책 권수, 재고 합계, 평균 가격을 응답하세요.
# {"count": 3, "total_stock": 12, "avg_price": 27000.0} (책이 없으면 avg_price 는 0)


# 강의내용
@book_router.get("/books/stats", response_model=BookStats) #BookStats 추가
def books_stats() -> dict:
    count = len(book_list) # 책권수
    if book_list:
        total_stock = sum(book.stock for book in book_list) # stock 합계(sum)
    else:
        total_stock = 0
    # 전체 잭 가격 / 책의 권수
    if count == 0:
        avg_price = 0
    else:
        avg_price = sum(book.price for book in book_list) / count
    return {"count": count, "total_stock": total_stock, "avg_price": avg_price}

# 강의내용 코드 꼬임 방지로 아래로 이동
# GET	/books/{book_id}	단건 조회
@book_router.get("/books/{book_id}", response_model=Bookout) # Bookout 추가
def get_books(book_id:int) -> dict:
    book = find_book(book_id)
    return book
    # for item in book_list:
    #     if item.id == book_id:
    #         # return {"book":item}
    #         return item
    # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 ID book이 없습니다")

# ## 문제1) 상태 코드
# - 도서 추가 성공 : 201
# - 같은 id 추가 : 409 (`HTTPException`)
# - 없는 id 조회/수정/삭제 : 404
# - 삭제 성공 : 204 (바디 없음)


# ## 문제3) 재고 차감
# - POST /books/{book_id}/order?quantity=2 : 재고를 quantity 만큼 줄이세요
# - 재고가 부족하면 사용자 정의 예외 `OutOfStockError` → 예외 처리기에서 409 와
# `{"error": "OUT_OF_STOCK", "title": 책제목, "stock": 남은재고}` 응답
# - 성공하면 `{"message": "주문 완료", "stock": 남은재고}`

class OutOfStockError(Exception):
    # def __init__(self, title:str, stock:int):
    #     self.title = title
    #     self.stock = stock

    def __init__(self, book:Book):
        self.book = book    # book.title book.stock


@book_router.post("/books/{book_id}/order")
def order_book(book_id:int, quantity:int = 1):
    # book_id 이 책을 찾아서 남은 재고(stock) < quantity
    book = find_book(book_id)
    if book.stock < quantity:
        raise OutOfStockError(book)
    book.stock -= quantity
    
    # for book in book_list:
    #     if book.id == book_id:
    #         if book.stock < quantity:
    #             raise OutOfStockError(book) #(title=book.title, stock=book.stock)
    #         book.stock -= quantity
    #         return {"message": "주문 완료", "stock": book.stock}
    # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 ID book이 없습니다")


# ## 문제4)
# 없는 책을 찾는 코드가 여러 번 반복됩니다. `find_book(book_id) -> Book` 함수를 만들어서
# 없으면 그 함수 안에서 404 를 raise 하게 바꾸세요.

def find_book(book_id:int) -> Book:
    # 책 찾기
    for book in book_list:
        if book.id == book_id:
            return book
    # 못찾으면
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="해당 ID book이 없습니다")
