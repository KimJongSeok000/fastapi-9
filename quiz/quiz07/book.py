# book.py

# 문제2) book.py - APIRouter (book_router)
# 메서드	경로	기능
# POST	/books	도서 추가 (같은 id 가 있으면 추가하지 않고 메시지)
# GET	/books	전체 조회. 쿼리 매개변수 author(생략 가능)가 있으면 저자가 같은 책만
# GET	/books/{book_id}	단건 조회
# PUT	/books/{book_id}	수정
# DELETE	/books/{book_id}	삭제

from fastapi import APIRouter, Path, Query
from model import Book, BookUpdate
from typing import Annotated

book_router = APIRouter()
# book_router = APIRouter(prefix="/api", tags=["도서"]) # 문제 5 - book.py에서도 등록가능

book_list:list[Book] = []

# POST	/books	도서 추가 (같은 id 가 있으면 추가하지 않고 메시지)
'''
@book_router.post("/books")
def add_book(book:Book) -> dict:
    for item in book_list:
        if item.id == book.id:
                return {"message": "이미 존재하는 id입니다"}
    book_list.append(book)
    return {"message":"저장 성공"}
'''
# 강의내용
@book_router.post("/books")
def add_book(book : Book) -> dict:
    for item in book_list:
        if item.id == book.id:
                return {"message": "book 등록불가 id중복"}
    book_list.append(book)
    return {"message":"저장성공"}

# GET	/books	전체 조회. 쿼리 매개변수 author(생략 가능)가 있으면 저자가 같은 책만
'''
@book_router.get("/books")
def retrieve_books(author:str | None = Query(default=None)) -> dict:
    if author:
        result = [book for book in book_list if book.author == author]
        return {"book":result}
    return {"book":book_list}
'''
# 강의내용
@book_router.get("/books")
def get_books(author:str | None = None) -> dict:
    if author is None:
        return {"books":book_list}
    
    result = [b for b in book_list if b.author == author]
    return {"books":result}

# GET	/books/{book_id}	단건 조회
'''
@book_router.get("/books/{book_id}")
def get_book(book_id: Annotated[int, Path(title="book 조회시 식별자 id")]) -> dict:
    for book in book_list:
        if book.id == book_id:
            return {"book":book}
    return {"message":"조회하려는 id가 없습니다"}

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
'''
@book_router.put("/books/{book_id}")
def update_book(book_id:int, book_data:BookUpdate) -> dict:
    for book in book_list:
        if book.id == book_id:
            book.title = book_data.tile
            book.author = book_data.author
            book.price = book_data.price
            book.stock = book_data.stock
            return {"message":"book 수정 성공","book":book}
    return {"message":"수정하려는 id가 없습니다"}
'''
# 강의내용
@book_router.put("/books/{book_id}")
def update_book(book_id:int, book_data:BookUpdate) -> dict:
    for item in book_list:
        if item.id == book_id:
            # item 수정하는 대상
            item.title = book_data.title
            item.author = book_data.author
            item.price = book_data.price
            item.stock = book_data.stock
            return {"message":"수정 완료"}
    return {"message":"해당 ID book이 없습니다"}

# DELETE	/books/{book_id}	삭제
'''
@book_router.delete("/books/{book_id}")
def delete_book(book_id:int) -> dict:
    for book in book_list:
            if book.id == book_id:
                book_list.remove(book)
                return {"message":"삭제되었습니다."}
    return {"message":"삭제 실패. 존재하지 않는 id입니다."}
'''
# 강의내용
@book_router.delete("/books/{book_id}")
def delete_book(book_id:int) -> dict:
    for book in book_list:
        if book.id == book_id:
            book_list.remove(book)
            return {"message":"삭제 완료"}
    return {"message":"해당 ID book이 없습니다"}

# 문제3)
# GET /books/search?keyword=파이썬 : 제목에 keyword 가 들어간 책 목록 (keyword 는 1글자 이상 필수)
# ※ /books/{book_id} 보다 먼저 등록해야 하는 이유를 주석으로 적으세요

# 강의내용
# 등록한 순서대로 우선순위를 가지고 작동함
# search라는 텍스트가 /books/{book_id} 경로중 {book_id}위치로 인식되어 작동함
# -> 수신 매개변수 타입은 int인데 str 텍스트가 전달된 것으로 인식되어 오류발생

@book_router.get("/books/search")
def search_book(keyword:Annotated[str, Query(min_length=1)]) -> dict:
    result = [book for book in book_list if keyword in book.title]
    return {"books":result, "keyword":keyword}
# 해당 코드를 단건조회 보다 위에 작성함

'''
@book_router.get("/books/search")
def search_book(keyword:Annotated[str, Query(min_length=1)]) -> dict:
    result = [ book for book in book_list if keyword in book.title]
    return {"keyword":keyword, "result":result}
# /books/{book_id}가 먼저 등록되면 나중에 입력한 /books/search 건은 무시된다.
# 그러면서 search가 int 타입이 아니기때문에 에러코드 422 Unprocessable Content가 발생한다.
'''

# 문제4)
# GET /books/stats : 전체 책 권수, 재고 합계, 평균 가격을 응답하세요.
# {"count": 3, "total_stock": 12, "avg_price": 27000.0} (책이 없으면 avg_price 는 0)

'''
@book_router.get("/books/stats")
def stats_book() -> dict:
    count = len(book_list)
    if count == 0:
        return {"count":0, "total_stock":0, "avg_price":0}
    total_stock = sum(book.stock for book in book_list)
    avg_price = sum(book.price for book in book_list) / count
    return {"count": count, "total_stock": total_stock, "avg_price": avg_price}
'''
# 강의내용
@book_router.get("/books/stats")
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
@book_router.get("/books/{book_id}")
def get_books(book_id:int) -> dict:
    for item in book_list:
        if item.id == book_id:
            return {"book":item}
    return {"message":"해당 ID book이 업습니다"}