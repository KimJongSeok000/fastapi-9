# [FastAPI 퀴즈1 - 첫 API 만들기]

# 실행 : fastapi-9 폴더에서  uvicorn quiz.quiz01:app --reload

from fastapi import FastAPI

app = FastAPI()

# 문제1)
# GET /  요청에  {"message": "퀴즈1 API 입니다"}  를 응답하세요.

@app.get("/")
def welcome():
    return {"message": "퀴즈1 API 입니다"}


# 문제2)
# GET /me  요청에 자기소개를 응답하세요.
# {"name": "홍길동", "age": 25, "hobby": ["축구", "게임"]}

@app.get("/me")
def me():
    return {"name": "홍길동", "age": 25, "hobby": ["축구", "게임"]}


# 문제3)
# GET /menu  요청에 카페 메뉴 목록(딕셔너리 리스트)을 응답하세요.
# [{"name": "아메리카노", "price": 4500}, {"name": "라떼", "price": 5000}, {"name": "녹차", "price": 4800}]

menu_list = [
    {"name": "아메리카노", "price": 4500},
    {"name": "라떼", "price": 5000},
    {"name": "녹차", "price": 4800}
    ]

@app.get("/menu")
def menu():
    return [{"name": "아메리카노", "price": 4500}, {"name": "라떼", "price": 5000}, {"name": "녹차", "price": 4800}]
#   return menu_list
# 강의내용 - menu_list 추가하여 사용


# 문제4)
# GET /menu/cheap  요청에 메뉴 중 5000원 미만인 메뉴의 이름만 리스트로 응답하세요.
# (문제3 의 메뉴 리스트를 반복문으로 걸러서 만드세요)  → ["아메리카노", "녹차"]

@app.get("/menu/cheap")
def cheap_menu ():
    cheap_menus = []
    for i in menu(): # 강의에선 menu() 함수 대신 추가한 menu_list 사용
        if i["price"] < 5000:
            cheap_menus.append(i["name"])
    # cheap_menus = [menu["name"] for menu in menu_list if menu["price"] < 5000] 강의내용
    return cheap_menus


# 문제5)
# GET /today  요청에 오늘 날짜와 요일을 응답하세요. (datetime 모듈 사용)
# {"date": "2026-11-16", "weekday": "월"}

from datetime import date # 가급적 상단으로 이동하는게 좋다

@app.get("/today")
def today():
    WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
    return {"date": date.today(), "weekday": WEEKDAYS[date.today().weekday()]}

# 강의내용
@app.get("/today")
def today():
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]
    d = date.today()
    result = {"date":d, "weekday":weekdays[d.weekday()]}
    # d.weekday() = 1    (화요일)
    # weekday 표기 ->  0  1 2 3 4 5 6
    #                 월 화 수 목 금 토 일

    # if 결과값 == 1 같은 if문 사용도 가능
    
    # d.strftime("%a")
    # d.strftime("%A")
    return result

# 문제6)
# /docs 에 들어가서 위 API 들을 Try it out → Execute 로 실행해 보고,
# 없는 경로(/abc) 로 요청하면 어떤 응답과 상태 코드가 오는지 확인하세요.

# {"detail":"Not Found"} 404 Not Found