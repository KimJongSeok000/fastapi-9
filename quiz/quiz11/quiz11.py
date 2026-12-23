# 퀴즈11 Jinja 기본 문법 연습 (변수, 필터, if, for, set)
#   basic/jinja01.py, basic/jinja02.py 내용을 확인하는 쉬운 문제
#
# [실행] uvicorn quiz.quiz11.quiz11:app --reload  → http://127.0.0.1:8000
#   http://127.0.0.1:8000?member=true → 회원 화면 (문제 3)
# 템플릿 파일 : quiz/quiz11/templates/quiz11.html
#
# 이 파일은 고치지 않습니다. templates/quiz11.html 의 TODO 만 채우세요.
# 각 문제 아래 [정답] 주석과 화면에 나온 결과를 비교하세요.

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

products = [
    {"name": "아메리카노", "price": 4500, "stock": 10},
    {"name": "카페라테", "price": 5000, "stock": 0},
    {"name": "녹차", "price": 4000, "stock": 3},
]


@app.get("/")
async def index(request: Request, member: bool = False):
    return templates.TemplateResponse(request, "quiz11.html", {
        "shop": "fastapi cafe",
        "owner": {"name": "김사장", "phone": "010-1234-5678"},
        "open_year": 2020,
        "menus": ["아메리카노", "카페라테", "녹차"],
        "sales": 1234567.8,
        "notice": None,
        "member": member,
        "point": 1500,
        "products": products,
        "reviews": [],
        "hours": {"평일": "08:00 ~ 22:00", "주말": "10:00 ~ 20:00"},
    })
