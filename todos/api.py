
# 간단한 todo API

# 실행 todos 폴더로 이동해서 서버 실행
# 해당 폴더 경로를 시작점 기준으로 다른 모듈을 import 수행
# cd todos
# uvicorn api:app --reload

from fastapi import FastAPI

from todo import todo_router # todos 폴더 기준실행 -> 동일 경로에 todo.py

# api.py : FastAPI 앱 생성 + 경로별 라우터를 등록하는 시작파일
# todo.py : todo 관련 라우트 파일
# xxx.py
# zzz.py

app = FastAPI()

app.include_router(todo_router) # todo 라우터를 등록

# app.include_router(todo_router, prefix="/api", tags=["todo"])
# 127.0.0.1:8000/api/todo

@app.get("/")
def welcome() -> dict:
    return {"message":"todo app"}