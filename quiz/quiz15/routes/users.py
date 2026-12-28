

from fastapi import APIRouter, HTTPException, status

from models.users import User, UserSignIn, UserOut
from models.events import Event

user_router = APIRouter()

# user_router = APIRouter(prefix="/user", tags=["User"])

users = {}      # {email:User}


@user_router.post("/signup")
def signup_new_user(data: User) -> dict:
    
    #동일 사용자가 존재하면 중복X
    if data.email in users:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="이미 가입된 이메일입니다.")
    
    users[data.email] = data  # email(key) = User(data)
    
    return {"message":"가입 성공"}


@user_router.post("/signin")
def signin_user(user: UserSignIn) -> dict:
    # 이메일 존재여부
    if user.email not in users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="존재하지 않는 사용자입니다.")
    
    # 비밀번호 일치 여부
    # db역할 users -> User -> password     ==    요청정보 user -> password
    if users[user.email].password != user.password:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                            detail="잘못된 로그인 정보입니다.")
        
    return {"message":"로그인 성공"}    


## 문제3) 회원 응답에서 비밀번호 숨기기
# - `GET /user/` : 전체 회원 목록을 `list[UserOut]` 으로 응답 → password 가 나오지 않는지 확인
@user_router.get("/")
def get_users() -> list[UserOut]:

    # users = {}      # {email:User}
    # return users  불가능(users가 딕셔너리). valuse들만 모으면 User만 모임

    return list(users.values())


## 문제4) 내가 만든 이벤트
# - `GET /user/{email}/events` : 그 회원이 만든 이벤트 목록 (없는 회원 404)
@user_router.get("/{email}/events")
def get_user_events(email:str) -> list[Event]: # | None:   return시 오류방지
    if email not in users:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                            detail="존재하지 않는 사용자입니다.")

    # if users[email].events is None:
    #     users[email].events = []
    # None 시 오류 방지

    return users[email].events or []    # None일시 []로 반환
