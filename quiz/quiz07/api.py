# api.py

from fastapi import FastAPI

from book import book_router

app = FastAPI()

# app.include_router(book_router)
app.include_router(book_router, prefix="/api", tags=["도서"]) # 문제 5

# 문제5)
# api.py 에서 book_router 를 prefix="/api", tags=["도서"] 로 등록하고
# /docs 에서 경로가 어떻게 바뀌는지 확인하세요.
# 도서 태크로 book_router에 엮인 매서드들이 모이고 /api 하위 경로로 전환된다
