# 회원 관리 웹 (화면 Jinja ↔ 서버 FastAPI ↔ DB PostgreSQL)
#
# [준비] .env.example 을 복사해서 .env 로 저장 (DB 주소 확인), PostgreSQL 에 practice DB 가 있어야 함
# [실행] member-web 폴더에서  uvicorn main:app --reload   또는  python main.py
#        → http://127.0.0.1:8000

from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from database.connection import create_tables
from routes.members import member_router




app = FastAPI()
app.include_router(member_router, tags=["Member"])


@app.get("/")
def home():
    return RedirectResponse(url="/members")


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
