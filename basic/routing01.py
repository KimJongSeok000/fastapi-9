# FastAPI 라우팅
# 라우팅 : 요청(매서드 + 경로) 별로 처리할 함수 등록

# 인터넷 브라우저에서 경로입력 -> 요청  GET방식(HTTP 매서드들 중)
# POST, PUT, DELETE는 별도로 요청(툴활용, /docs 요청)

# fastapi-9 경로 기준 uvicorn basic.routing01:app --reload

from fastapi import FastAPI

app = FastAPI()

# list dict
# db 대용 변수로 활용
todo_list = [
    {"id":1, "item":"환경구축"},
    {"id":2, "item":"todos api 생성"}
    ]

# 1. 매서드별 데코레이터    @app.get    @app.post   @app.put    @app.delete     @app.patch
@app.get("/")
def welcome() -> dict:
    return {"message":"todo app"}

# 2. HTTP 매서드들 중에서 GET방식 요청이 왔을때 작동하는 함수 등록
@app.get("/todo")   # GET -> 조회용도
def retrieve_todos() -> dict:
    return {"todos":todo_list}     # todo_list 반환

# 3. 같은 경로 ("/todo")라도 HTTP 매서드가 다르면 구분이 됨

# 예시(비유)
# GET -> 엽서
# POST -> 택배박스

@app.post("/todo")  # POST -> 생성/등록 모드    # POST 요청시 바디 JSON을 매개변수로 받는다
def add_todo(todo:dict) -> dict:
    # todo:dict 매개변수 -> HTTP Body에 담긴 JSON 포맷이 dict(딕셔너리) 형태로 들어온다.
    print(todo)
    todo_list.append(todo)
    return {"message":"Todo added 성공"}

# 4. 다른 매서드 등록
@app.put("/todo", tags=["Todo"])
def update_todos(todo:dict) -> dict:
    return {"message":"PUT 요청", "date":todo}

@app.delete("/todo", tags=["Todo"])
def delete_todos() -> dict:
    return {"message":"DELETE 요청"}

# 5. 여러 매서드를 한번에 등록
@app.api_route("/ping", methods=["GET", "POST"])
def ping() -> dict:
    return {"message":"pong"}

# 6. 등록된 경로는 중복 불가. 여러개 등록하면 먼저등록이 우선
@app.get("/order")
def order1():
    return {"order":"order1"}

@app.get("/order") # 잘못 등록한 케이스
def order2():
    return {"order":"order2"}

# 7. 라우트 옵션 : /docs 문서에 표시되는 정보
@app.get(
        "/info",
        tags=["정보"],
        summary="서버 정보 조회",
        description="서버 내용 이름 정보 등 조회합니다"
        )
def info():
    return {"name":"info", "message":"hi"}

# 등록되지 않은 매서드로 경로 요청시 -> "detail": "Method Not Allowed"