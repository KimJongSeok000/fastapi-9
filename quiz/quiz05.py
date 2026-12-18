"""
경로 / 쿼리 매개변수 문제
범위 : 경로 매개변수 타입 변환, Path 검증, Enum, 쿼리 매개변수 기본값, Optional, Query 검증, list 쿼리, alias

실행 : uvicorn quiz.quiz05:app --reload (4-fastapi 폴더에서)
각 문제의 # TODO 부분을 채운 뒤 브라우저나 /docs 에서 요청해 보세요.
"""

from enum import Enum
from typing import Annotated

from fastapi import FastAPI, Path, Query

app = FastAPI()


# ------------------------------------------------------------
# 문제 1. 경로 매개변수 2개와 Enum
# ------------------------------------------------------------
# GET /students/{student_id}/scores/{subject}
# - student_id : 정수, 1 이상 100 이하 (Path 사용)
# - subject : kor, eng, math 중 하나만 허용 (Subject Enum 만들기)
# scores 에서 해당 학생의 과목 점수를 찾아 반환하세요.
# /students/1/scores/math → {"student_id": 1, "subject": "math", "score": 95}
# 학생이 없으면 → {"message": "학생이 없습니다"}
# /students/0/scores/math, /students/1/scores/art → 422 가 나오는지 확인

scores = {
1: {"kor": 90, "eng": 85, "math": 95},
2: {"kor": 70, "eng": 100, "math": 80},
}

# TODO
class Subject(str, Enum):
    kor = "kor"
    eng = "eng"
    math = "math"

@app.get("/students/{student_id}/scores/{subject}")
def get_score(student_id:Annotated[int, Path(ge=1, le=100)], subject:Subject) ->dict:
    if student_id not in scores:
        return {"message": "학생이 없습니다"}
    return {"student_id":student_id, "subject":subject, "score":scores[student_id][subject]}

# 강의내용
class Subject(str, Enum):
    kor = "kor"
    eng = "eng"
    math = "math"

@app.get("/students/{student_id}/scores/{subject}")
def get_student_score(
    student_id:Annotated[int, Path(ge=1, le=100)],
    subject:Subject) -> dict:
    # for key in scores:
        # if key == student_id:
    if student_id not in scores:
        return  {"message": "학생이 없습니다"}
    result = {"student_id":student_id, "subject":subject, "score":scores[student_id][subject]}
    return result



# ------------------------------------------------------------
# 문제 2. 페이지 나누기 (쿼리 매개변수 기본값과 검증)
# ------------------------------------------------------------
# GET /products?skip=0&limit=3
# - skip : 정수, 기본값 0, 0 이상
# - limit : 정수, 기본값 3, 1 이상 10 이하
# products 에서 skip 개를 건너뛰고 limit 개를 반환하세요. 전체 개수도 함께 반환합니다.
# /products → {"total": 7, "items": ["사과", "바나나", "포도"]}
# /products?skip=5&limit=3 → {"total": 7, "items": ["딸기", "수박"]}
# /products?limit=20 → 422

products = ["사과", "바나나", "포도", "귤", "배", "딸기", "수박"]

# TODO
@app.get("/products")
def get_products(skip:Annotated[int, Query(ge=0)] = 0,
                limit:Annotated[int, Query(ge=1, le=10)] = 3) -> dict:
    result = products[skip:skip + limit]
    return {"total":len(products), "items":result}

# 강의내용
@app.get("/products")
def get_products(
    skip: Annotated[int, Query(ge=0)] = 0 ,
    limit: Annotated[int, Query(ge=1, le=10)] = 3) -> dict:
    # products[skip:skip+limit]
    result = {"total":len(products), "item":[products[skip:skip+limit]]}
    return result



# ------------------------------------------------------------
# 문제 3. 선택 쿼리 매개변수로 조건 검색
# ------------------------------------------------------------
# GET /books
# - keyword : 문자열 또는 None, 기본값 None (제목에 포함된 책)
# - min_price : 정수 또는 None, 기본값 None, 0 이상 (이 가격 이상)
# - max_price : 정수 또는 None, 기본값 None, 0 이상 (이 가격 이하)
# 값이 들어온 조건만 적용해서 걸러낸 책 목록과 개수를 반환하세요.
# min_price 가 max_price 보다 크면 {"message": "가격 범위가 잘못되었습니다"} 를 반환하세요.
# /books → 4권 전부
# /books?keyword=파이썬 → 2권
# /books?keyword=파이썬&max_price=30000 → 1권
# /books?min_price=30000&max_price=10000 → message

books = [
{"title": "파이썬 코딩 도장", "price": 32000},
{"title": "혼자 공부하는 파이썬", "price": 22000},
{"title": "FastAPI 웹 개발", "price": 30000},
{"title": "자바의 정석", "price": 36000},
]

# TODO
@app.get("/books")
def get_book(keyword:str|None = None,
            min_price:Annotated[int|None, Query(ge=0)] = None,
            max_price:Annotated[int|None, Query(ge=0)] = None
            ) -> dict:
    if min_price is not None and max_price is not None:
        if min_price > max_price:
            return {"message": "가격 범위가 잘못되었습니다"}
    result = books
    if keyword is not None:
        result = [b for b in result if keyword in b["title"]]
    if min_price is not None:
        result = [b for b in result if b["price"] >= min_price]
    if max_price is not None:
        result = [b for b in result if b["price"] <= max_price]
    return {"book list":result, "count":len(result)}

# 강의내용
@app.get("/books")
def search_books(
    keyword: str|None = None,
    min_price:Annotated[int|None, Query(ge=0)] = None,
    max_price:Annotated[int|None, Query(ge=0)] = None) -> dict:

    if min_price is not None and max_price is not None: # 둘 다 None이 아닐때만 적용
        if min_price > max_price:   # None 일때 비교하면 오류발생
            return {"message": "가격 범위가 잘못되었습니다"}

    result = books

    # for book in books:    # 모든 조건이 충족되어야 오류가 발생하지 않는다
    #     if keyword in book["title"] and (min_price <= book["price"] <= max_price):
    #         result.append(book)

    # keyword 검색
    if keyword is not None:
        # for book in books:
        #     if keyword in book["title"]:
        #         result.append(book)
        result = [book for book in result if keyword in book["title"]]

    # min_price 보다 크다
    if min_price is not None:
    #     for book in books:
    #         if min_price <= book["price"]:
        result = [book for book in result if min_price <= book["price"]]

    # max_price 보다 작다
    if max_price is not None:
        result = [book for book in result if max_price >= book["price"]]

    return {"count":len(result), "result":result}



# ------------------------------------------------------------
# 문제 4. 여러 값을 받는 쿼리와 alias
# ------------------------------------------------------------
# GET /menus?menu-tag=매운&menu-tag=국물
# - menu_tag : 문자열 리스트, 기본값 빈 리스트
# URL 에서는 menu-tag 라는 이름으로 받기 (alias)
# 보낸 태그를 모두 가진 메뉴 이름만 반환하세요. 태그를 안 보내면 전체 메뉴 이름을 반환합니다.
# /menus → ["김치찌개", "떡볶이", "된장찌개", "냉면"]
# /menus?menu-tag=매운 → ["김치찌개", "떡볶이"]
# /menus?menu-tag=매운&menu-tag=국물 → ["김치찌개"]
# (생각해 보기) /menus?menu_tag=매운 으로 요청하면 결과가 어떻게 되는지 확인하고 이유를 적어 보세요.

menus = [
{"name": "김치찌개", "tags": ["매운", "국물"]},
{"name": "떡볶이", "tags": ["매운", "분식"]},
{"name": "된장찌개", "tags": ["국물"]},
{"name": "냉면", "tags": ["차가운", "면"]},
]

# TODO
@app.get("/menus")
def get_menus_tag(menu_tag:Annotated[list[str], Query(alias="menu-tag")]= []) -> list[str]:
    if menu_tag == []:
        return [m["name"] for m in menus]

# 강의내용

@app.get("/menus")
def get_menus(
    menu_tag:Annotated[list[str], Query(alias="menu-tag")] = []
    # menu_rag:Annotated[list[str], Query(alias="menu-tag", default_factory=list)]
    ) -> dict:

    result = []
    # if menu_tag == []:

    # if not menu_tag:    # 리스트가 빈값이면 False   -> not False -> True
    #     result = [ menu["name"] for menu in menus] 
    # else:   # 태그가 있으면 태그를 포함하는지 비교
    #     for menu in menus:
    #         tag_has = True
    #         for tag in menu_tag:    # ["매운", "국물"]
    #             if tag not in menu["tags"]: # 지금 조건 태그를 가지고있지 않으면
    #                 tag_has = False
    #                 break

    #         if tag_has:
    #             result.append(menu["name"])

    # if not menu_tag:    # 리스트가 빈값이면 False   -> not False -> True
    #     result = [ menu["name"] for menu in menus] 
    # else:   # 태그가 있으면 태그를 포함하는지 비교
    # for menu in menus:
    #     tag_has = True
    #     for tag in menu_tag:    # ["매운", "국물"]
    #         if tag not in menu["tags"]: # 지금 조건 태그를 가지고있지 않으면
    #             tag_has = False
    #             break

    #     if tag_has:
    #         result.append(menu["name"])

                        # all() 내부의 값이 모두 True면 -> 결과 True
                        # all([True, True, True]) -> True
                        # all([True, True, False]) -> False
                        # all([]) -> True
                        # bool([])은 False지만 all([])은 내부에 순환할 것이 없으므로 True, 단 all([[]])는 빈 배열을 False로 본다.
    result = [menu["name"] for menu in menus if all(tag in menu["tags"] for tag in menu_tag)]

    return {"menus":result}


