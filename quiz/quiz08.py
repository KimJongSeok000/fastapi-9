'''
[FastAPI 퀴즈8 - 응답 모델]

실행 : uvicorn quiz.quiz08:app --reload

회원 정보에는 비밀번호가 들어있지만, 응답에는 절대 비밀번호가 나가면 안 됩니다.


문제1)
모델 3개를 만드세요.
  - UserIn  : username(str), password(str), email(str), nickname(str, 생략 가능)  → 가입 요청 바디
  - UserOut : username, email, nickname                                         → 응답 모델
  - UserList: users(UserOut 리스트)


문제2)
POST /users : UserIn 으로 받아서 users 리스트에 저장하고,
상태 코드 201 로 저장한 회원을 응답하세요. 응답 모델은 UserOut (password 가 빠지는지 확인)


문제3)
GET /users : 전체 회원을 UserList 응답 모델로 응답하세요.


문제4)
GET /users/{username} : 회원 한 명을 UserOut 으로 응답하세요.
nickname 을 넣지 않은 회원은 응답에 nickname 이 아예 나오지 않게 하세요. (response_model_exclude_unset)


문제5)
GET /users/{username}/summary : 반환 타입 표기(-> 모델) 방식으로
{"username": ..., "email_domain": "example.com"} 모양의 UserSummary 모델을 응답하세요.
'''
from fastapi import FastAPI, status
from pydantic import BaseModel
app = FastAPI()

# 문제1)
# 모델 3개를 만드세요.
#   - UserIn  : username(str), password(str), email(str), nickname(str, 생략 가능)  → 가입 요청 바디
#   - UserOut : username, email, nickname                                         → 응답 모델
#   - UserList: users(UserOut 리스트)

class UserIn(BaseModel):
    username:str
    password:str
    email:str
    nickname:str|None = None

class UserOut(BaseModel):
    username:str
    email:str
    nickname:str|None = None

class UserList(BaseModel):
    users:list[UserOut]

class UserSummary(BaseModel):
    username:str
    email_domain:str

# 문제2)
# POST /users : UserIn 으로 받아서 users 리스트에 저장하고,
# 상태 코드 201 로 저장한 회원을 응답하세요. 응답 모델은 UserOut (password 가 빠지는지 확인)
'''
users:list[UserIn] = []
@app.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserOut)
def create_user(user:UserIn):
    users.append(user)
    return user
'''

# 강의내용
users:list[UserOut] = [
    UserIn(username="name1", password="pw1", email="user1@user.com", nickname="nick1"),
    UserIn(username="name2", password="pw2", email="user2@user.com", nickname=None),
    UserIn(username="name3", password="pw3", email="user3@user.com")
]

@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def add_user(userIn:UserIn):
    users.append(userIn)
    return userIn


# 문제3)
# GET /users : 전체 회원을 UserList 응답 모델로 응답하세요.
'''
@app.get("/users", response_model=UserList)
def retrieve_users_list():
    return {"users":users}
'''

# 강의내용
@app.get("/users", response_model=UserList)
def get_users():
    return {"users":users}


# 문제4)
# GET /users/{username} : 회원 한 명을 UserOut 으로 응답하세요.
# nickname 을 넣지 않은 회원은 응답에 nickname 이 아예 나오지 않게 하세요. (response_model_exclude_unset)
'''
@app.get("/users/{username}", response_model=UserOut, response_model_exclude_unset=True)
def search_user(username:str) -> dict:
    for user in users:  
        if user.username == username:
            return user.model_dump(exclude_unset=True)
'''

# 강의내용
@app.get("/users/{username}", response_model=UserOut, response_model_exclude_unset=True)
def get_user(username:str):
    for user in users:  
        if user.username == username:
            # return user
            print(user.model_dump())
            print(user.model_dump(exclude_unset=True))
            return user.model_dump(exclude_unset=True)
    # return {"message":"유저가 없습니다."} # 그냥은 불가
    # raise HTTPException
    return {"username":"없음", "email":"없음"} # 다소 억지
# UserIn((username="name3", password="pw3", email="user3@user.com") 생성
# UserIn((username="name3", password="pw3", email="user3@user.com" nickname=None) 데이터, None 셋팅으로 인식


# 문제5)
# GET /users/{username}/summary : 반환 타입 표기(-> 모델) 방식으로
# {"username": ..., "email_domain": "example.com"} 모양의 UserSummary 모델을 응답하세요.
'''
@app.get("/users/{username}/summary")
def summary_user(username:str) -> UserSummary:
    for user in users:
        if user.username == username:
            domain = user.email.split("@")[-1]
            return UserSummary(username=user.username, email_domain=domain)
'''

# 강의내용

@app.get("/users/{username}/summary")
def user_summary(username:str) -> UserSummary:
    for user in users:
        if user.username == username:
            print(user.username)
            print(user.email.split("@")[1])
            return UserSummary(username=user.username, email_domain=user.email.split("@")[1])