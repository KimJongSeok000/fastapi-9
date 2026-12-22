'''
[FastAPI 퀴즈9 - 오류 처리]


실행 : uvicorn quiz.quiz9:app --reload


간단한 은행 계좌 API 를 만듭니다. accounts 딕셔너리를 사용하세요.


문제1)
GET /accounts/{owner} : 잔액을 응답하세요. {"owner": "hong", "balance": 10000}
없는 계좌면 HTTPException 으로 404, detail "계좌가 없습니다"


문제2)
POST /accounts : 바디 {"owner": "lee", "balance": 0} 로 계좌를 만드세요. 성공하면 201.
이미 있는 owner 면 409, detail "이미 있는 계좌입니다"


문제3)
POST /accounts/{owner}/withdraw?amount=5000 : 출금하세요.
  - amount 가 0 이하이면 400, detail "출금액은 0보다 커야 합니다"
  - 잔액보다 많으면 사용자 정의 예외 InsufficientBalanceError 를 raise 하고,
    예외 처리기에서 400 상태 코드와
    {"error": "INSUFFICIENT_BALANCE", "balance": 현재잔액, "requested": 요청금액} 으로 응답하세요.


문제4)
POST /transfer : 바디 {"sender": "hong", "receiver": "kim", "amount": 3000} 로 이체하세요.
보내는 사람/받는 사람이 없으면 404, 잔액이 부족하면 문제3 의 예외를 그대로 사용하세요.
(출금 로직을 함수 withdraw(owner, amount) 로 만들어 문제3, 4 에서 같이 쓰세요)
'''



from fastapi import FastAPI, HTTPException, status, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

accounts = {"hong":10000, "lee":0, "kim":3000}

# 문제1)
# GET /accounts/{owner} : 잔액을 응답하세요. {"owner": "hong", "balance": 10000}
# 없는 계좌면 HTTPException 으로 404, detail "계좌가 없습니다"
'''
@app.get("/accounts/{owner}")
def get_account(owner:str) -> dict:
    if owner not in accounts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="계좌가 없습니다"
            )
    return {"owner":owner, "balance":accounts[owner]}
'''

# 강의내용
@app.get("/accounts/{owner}")
def get_account(owner:str) -> dict:
    if owner not in accounts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="계좌가 없습니다"
        )
    return {"owner":owner, "balance":accounts[owner]}


# 문제2)
# POST /accounts : 바디 {"owner": "lee", "balance": 0} 로 계좌를 만드세요. 성공하면 201.
# 이미 있는 owner 면 409, detail "이미 있는 계좌입니다"

'''
class CreateAccount(BaseModel):
    owner:str
    balance:int

@app.post("/accounts", status_code=status.HTTP_201_CREATED)
def add_account(account:CreateAccount) -> dict:
    if account.owner in accounts:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 있는 계좌입니다"
            )
    return {"owner":account.owner, "balance":account.balance}
'''

# 강의내용
class Account(BaseModel):
    owner: str
    balance: int

@app.post("/accounts", status_code=status.HTTP_201_CREATED)
def create_account(account:Account) -> dict:
    if account.owner in accounts:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="이미 있는 계좌입니다")
    accounts[account.owner] = account.balance
    return {"message":"계좌 생성 성공"}


# 문제3)
# POST /accounts/{owner}/withdraw?amount=5000 : 출금하세요.
#   - amount 가 0 이하이면 400, detail "출금액은 0보다 커야 합니다"
#   - 잔액보다 많으면 사용자 정의 예외 InsufficientBalanceError 를 raise 하고,
#     예외 처리기에서 400 상태 코드와
#     {"error": "INSUFFICIENT_BALANCE", "balance": 현재잔액, "requested": 요청금액} 으로 응답하세요.

'''
class InsufficientBalanceError(Exception):
    def __init__(self, balance:int, requested:int):
        self.balance = balance
        self.requested = requested

@app.exception_handler(InsufficientBalanceError)
def insufficient_balance_error(request:Request, ex:InsufficientBalanceError):
    return JSONResponse(
    status_code=status.HTTP_400_BAD_REQUEST,
    content={"error":"INSUFFICIENT_BALANCE", "balance":ex.balance, "requested":ex.requested}
    )

@app.post("/accounts/{owner}/withdraw")
def account_withdraw(owner:str, amount:int) -> dict:
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="출금액은 0보다 커야 합니다"
            )
    if amount > accounts[owner]:
        raise InsufficientBalanceError(balance=accounts[owner], requested=amount)
    accounts[owner] -= amount
    return {"owner":owner, "balance":accounts[owner]}
'''

# 강의내용

@app.post("/accounts/{owner}/withdraw")
def withdraw_amount(owner:str, amount:int) -> dict:

    '''
    if amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="출금액은 0보다 커야 합니다")
    # 잔액이 부족하면
    # raise InsufficientBalanceError()
    if accounts[owner] < amount :
        raise InsufficientBalanceError(balance=accounts[owner], requested=amount)
        # raise InsufficientBalanceError(accounts[owner], amount)
    
    accounts[owner] = accounts[owner] - amount
    '''
    check_account(owner)
    balance = withdraw(owner, amount)
    # return {"message":"출금완료", "출금액":amount, "계좌잔액":accounts[owner]}
    return {"message":"출금완료", "출금액":amount, "계좌잔액":balance}

# 커스텀 에러 생성
class InsufficientBalanceError(Exception):
    def __init__(self, balance:int, requested:int):
        self.balance = balance
        self.requested = requested

@app.exception_handler(InsufficientBalanceError)
def insufficient_balance_handler(request:Request, ex:InsufficientBalanceError):
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST,
                        content={"error": "INSUFFICIENT_BALANCE",
                                "balance": ex.balance, "requested": ex.requested})



# 문제4)
# POST /transfer : 바디 {"sender": "hong", "receiver": "kim", "amount": 3000} 로 이체하세요.
# 보내는 사람/받는 사람이 없으면 404, 잔액이 부족하면 문제3 의 예외를 그대로 사용하세요.
# (출금 로직을 함수 withdraw(owner, amount) 로 만들어 문제3, 4 에서 같이 쓰세요)

'''
class Transfer(BaseModel):
    sender:str
    receiver:str
    amount:int

def withdraw(owner, amount) -> int:
    if owner not in accounts:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="보내는 사람 혹은 받는 사람의 계좌가 없습니다"
            )
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="출금액은 0보다 커야 합니다"
            )
    if amount > accounts[owner]:
        raise InsufficientBalanceError(balance=accounts[owner], requested=amount)
    accounts[owner] -= amount
    return accounts[owner]

@app.post("/transfer")
def transfer(transfer:Transfer) -> dict:
    if (transfer.sender not in accounts) or (transfer.receiver not in accounts):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="보내는 사람 혹은 받는 사람의 계좌가 없습니다"
            )
    withdraw(transfer.sender, transfer.amount)
    # 여기까지 작성
'''

# 강의내용
class Transfer(BaseModel):
    sender:str
    receiver:str
    amount:int

@app.post("/transfer")
def transfer_amount(transfer:Transfer) -> dict:
    
    check_account(transfer.sender) # check_account 함수가 withdraw 내에 있어서 생략가능
    check_account(transfer.receiver)

    # if transfer.sender not in accounts:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="계좌가 없습니다")
    # if transfer.receiver not in accounts:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="계좌가 없습니다")
    # check_account 함수내에서 처리

    # if accounts[transfer.sender] < transfer.amount :
    #     raise InsufficientBalanceError(balance=accounts[transfer.sender], requested=transfer.amount)
    # withdraw 함수내에서 처리

    # 송신자의 계좌에서 -amount
    # 수신자의 계좌에서 +amount

    # withdraw(owner, amount)

    # accounts[transfer.sender] -= transfer.amount
    withdraw(transfer.sender, transfer.amount)
    accounts[transfer.receiver] += transfer.amount
    return {"message":"이체 완료", "sender":transfer.sender, "recevier":transfer.receiver, "amount":transfer.amount}

# 문제 3과 4에서 같이 쓰는 함수
def withdraw(owner:str, amount:int) -> int:     # 출금처리

    check_account(owner)

    if amount <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="출금액은 0보다 커야 합니다")
    
        # 잔액이 부족하면
        # raise InsufficientBalanceError()
    if accounts[owner] < amount :
        raise InsufficientBalanceError(balance=accounts[owner], requested=amount)
        # raise InsufficientBalanceError(accounts[owner], amount)
    
    accounts[owner] = accounts[owner] - amount

    # 잔액
    return accounts[owner]
    # 출금액
    # return amount
    # 정보를 합산해서
    # return {"출금액":amount, "계좌잔액":accounts[owner]}

# 입금처리함수
# def deposit(owner:str, amount:int) -> int:

# exist_account
def check_account(owner:str) -> None:
    if owner not in accounts:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="계좌가 없습니다")