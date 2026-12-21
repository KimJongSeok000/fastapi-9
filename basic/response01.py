# response 응답

# 응답 = 상태코드 + 헤더 + 바디

# FastAPI 응답 기본 구조 : return 값을 JSON 변환, 상태코드 200, 헤더 cotent type : application/json

from fastapi import FastAPI, status, Response
from fastapi.responses import JSONResponse, PlainTextResponse, HTMLResponse, RedirectResponse
app = FastAPI()

items = {1:"카보드", 2:"마우스"}

# 1. 기본 응답 200OK + JSON
@app.get("/items")
def get_item() -> dict:
    return {"items":items}

# 2. 응답 상태코드 지정     status_code=
# 404 200 X
# status 상수 코드
@app.post("/items", status_code= status.HTTP_201_CREATED)
def add_item(name:str) -> dict:
    new_id = max(items) + 1
    items[new_id] = name
    return {"message":"추가 완료", "id":new_id}

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id:int):
    items.pop(item_id, None)
    # return {"message":"삭제성공"}

# 3. Response 객체 활용 : 헤더, 쿠키, 상태코드 설정
@app.get("/header")
def with_header(reponse:Response) -> dict:
    reponse.headers["X-Message"] = "hello"  # 사용자 정의한 커스텀 헤더
    reponse.set_cookie(key="visited", value="yes") # 쿠기
    return {"message":"Cookie Header 응답"}

@app.get("/check/{item_id}")
def check(item_id:int, reponse:Response) -> dict:
    if item_id not in items: # 찾는게 없으면 404로 응답
        reponse.status_code = status.HTTP_404_NOT_FOUND # not found
        return {"message":"해당 id 아이템 없음"}
    return {"item":items[item_id]}

# 4. 응답 클래스 단위로 직접 반환
@app.get("/json")
def json_reponse():
    return JSONResponse(
        content={"message":"json response"},
        status_code=status.HTTP_202_ACCEPTED,
        headers={"X-message":"fastapi"}
        )

@app.get("/text", response_class=PlainTextResponse) # content-type: text/plain  - 일반 text로 인식
def text():
    return "그냥 plain text"

@app.get("/html", response_class=HTMLResponse)
def html():
    return "<h1>HTML response 활용</h1>"

@app.get("/go")
def go():
    return RedirectResponse(url="/items") # 브라우저가 이 응답을 밥고 /items 경로로 다시 재요청 -> 경로이동
    # 응답코드 307

# 5. 상태 코드 상수들
print(
    status.HTTP_200_OK, status.HTTP_201_CREATED, status.HTTP_204_NO_CONTENT,
    status.HTTP_303_SEE_OTHER, status.HTTP_307_TEMPORARY_REDIRECT,
    status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN,
    status.HTTP_404_NOT_FOUND,
    status.HTTP_500_INTERNAL_SERVER_ERROR
)
