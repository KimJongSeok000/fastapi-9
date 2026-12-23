# FastAPI
# 화면 view 구성용 탬플릿 엔진 -> Jinja

# jinja2 패키지

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates

from pathlib import Path
from datetime import datetime

app = FastAPI()

# templates 폴더위치 : 현재 실행하는 이 파일(app)의 경로 아래 templates 폴더
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

@app.get("/")
def index(request:Request):

    context = {
        "name":"나이름",
        "age":25,
        "price":50000.789,
        "message":"jinja templates",
        "html_text":"<b>bold</b>",
        "fruits":["사과", "포도", "딸기"],
        "user":{"id":"userid", "name":"username"},
        "empty":None,
        "now":datetime.now()
    }
    # return context
    return templates.TemplateResponse(request, "jinja01.html", context)

# jinja 문법
#   {{ ... }} 값 출력 (변수, 계산식, 함수)
#   {% ... %} 문법 (if, for, macro, block)
#   {# ... #} 주석

