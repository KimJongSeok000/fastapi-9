# --------------------------------------------------
# 개념 확인
# --------------------------------------------------

# [문제 1] 아래 기능에 알맞은 HTTP 메서드를 적으세요.

# - 가계부 내역 전체 조회 : ________ GET
# - 가계부 내역 추가 : ________ POST
# - 3번 내역의 내용 변경 : ________ PATCH
# - 3번 내역 삭제 : ________ DELETE


# [문제 2] 아래 요청에서 3, food, {"title": "점심"} 은 각각
# 경로 매개변수, 쿼리 매개변수, 요청 바디 중 무엇인가요?

# PUT /expenses/3?category=food
# {"title": "점심"}

# - 3 : ________ 경로 매개변수
# - food : ________ 쿼리 매개변수
# - {"title": "점심"} : ________ 요청 바디


# [문제 3] 아래 모델로 1)~4) 를 만들면 성공할까요, 실패할까요?
# 성공하면 저장되는 값도 적으세요.

# class Expense(BaseModel):
# title: str
# amount: int = Field(gt=0)
# memo: str | None = None

# 1) Expense(title="커피", amount="4500")           - 성공. {"title":"커피", "amount":4500} FastAPI에서 문자열 "4500"을 숫자열 4500으로 자동 변환한다,
# 2) Expense(title="커피", amount=0)                - 실패. gt=0은 0초과를 의미하여 0은 검증에 위배된다.
# 3) Expense(title="커피", amount=4500, memo=None)  - 성공. memo는 str이거나 None이 가능하며 초기값 None이다.
# 4) Expense(title=4500, amount=4500)               - 실패. 타이틀은 str타입이여야 한다.


# [문제 4] Field(gt=0) 과 Field(ge=0) 의 차이를 적으세요.
# ge=0(greater than or equal) : 0 이상(>=)
# gt=0(greater than) : 0 초과(>)


# [문제 5] FastAPI 가 요청을 검증하다가 실패하면 어떤 상태 코드를 응답하나요?
# 위 3번의 2) 처럼 바디 값이 잘못된 요청을 보냈을 때
# 422 Unprocessable Entity
# 응답의 detail 안에서 어떤 필드가 잘못됐는지는 어디를 보면 알 수 있나요?
# loc 확인

# [문제 6] 아래 두 코드의 차이를 설명하세요.
# /tags?tag=a&tag=b 로 요청하면 각각 결과가 어떻게 되나요?

# async def tags(tag: list[str] = []) -> dict: ...
# {"tag":[]}    - 쿼리 매개변수 없음
# async def tags(tag: Annotated[list[str], Query()] = []) -> dict: ...
# {"tag":["a", "b"]}    - 문자열 리스트를 쿼리 매개변수로 받음


# [문제 7] APIRouter 를 쓰는 이유를 적고, 라우터를 앱에 연결하는 코드를 적으세요.
# 한 파일에 모든 정보를 담으면 찾기도 복잡하고 수정하는데 문제가 발생할 확률이 올라간다.
# 기능별로 파일을 나눠놓고 관리하면 찾기도 수정하기도 쉬워진다.
# app.include_router(라우터변수명)


# [문제 8] 아래 순서로 라우트를 만들면 /expenses/summary 요청이 어떻게 될까요?
# 이유와 고치는 방법을 적으세요.

# @router.get("/expenses/{expense_id}")
# async def get_expense(expense_id: int) -> dict: ...
# 해당 코드가 아래 코드보다 위에 있어서 우선 실행되어 문제가 발생한다
# 숫자열이 들어가야할 id 자리에 문자열 summary가 들어가서 422 Unprocessable Entity 에러 발생한다.

# @router.get("/expenses/summary")
# async def get_summary() -> dict: ...
# 위의 코드가 우선시 되어 해당 코드는 실행되지 않는다

# @router.get("/expenses/summary")
# async def get_summary() -> dict: ...

# @router.get("/expenses/{expense_id}")
# async def get_expense(expense_id: int) -> dict: ...
# 순서로 고정 경로를 위로 보내고 매개변수가 포함된 경로를 아래로 내려 /expenses/summary 요청시 에러가 나지 않게 한다