# api.py

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from book import book_router, OutOfStockError

app = FastAPI()

# app.include_router(book_router)
app.include_router(book_router, prefix="/api", tags=["도서"]) # 문제 5

# 문제5)
# api.py 에서 book_router 를 prefix="/api", tags=["도서"] 로 등록하고
# /docs 에서 경로가 어떻게 바뀌는지 확인하세요.
# 도서 태크로 book_router에 엮인 매서드들이 모이고 /api 하위 경로로 전환된다


# ## 문제3) 재고 차감
# - POST /books/{book_id}/order?quantity=2 : 재고를 quantity 만큼 줄이세요
# - 재고가 부족하면 사용자 정의 예외 `OutOfStockError` → 예외 처리기에서 409 와
# `{"error": "OUT_OF_STOCK", "title": 책제목, "stock": 남은재고}` 응답
# - 성공하면 `{"message": "주문 완료", "stock": 남은재고}`

@app.exception_handler(OutOfStockError)
def out_of_stock_handler(request:Request, ex:OutOfStockError):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT,
                        content={"error": "OUT_OF_STOCK",
                                "title": ex.book.title,
                                "stock": ex.book.stock}
                        )


# ## 문제4)
# 없는 책을 찾는 코드가 여러 번 반복됩니다. `find_book(book_id) -> Book` 함수를 만들어서
# 없으면 그 함수 안에서 404 를 raise 하게 바꾸세요.