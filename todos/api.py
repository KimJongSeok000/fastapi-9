
# 간단한 todo API

# 실행 todos 폴더로 이동해서 서버 실행
# 해당 폴더 경로를 시작점 기준으로 다른 모듈을 import 수행
# cd todos
# uvicorn api:app --reload

from fastapi import FastAPI

app = FastAPI()

# list dict
# db 대용 변수로 활용
todo_list = [
    {"id":1, "item":"환경구축"},
    {"id":2, "item":"todos api 생성"}
    ]

@app.get("/")
def welcome() -> dict:
    return {"message":"todo app"}

@app.get("/todo")
def retrieve_todos() -> dict:
    return {"todos":todo_list}