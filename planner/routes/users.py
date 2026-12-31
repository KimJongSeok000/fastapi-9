

from fastapi import APIRouter, HTTPException, status, Depends, Request, Form
from fastapi.responses import RedirectResponse
from models.users import User, UserSignIn, UserCreate, UserOut
from database.connection import get_session
from typing import Annotated
from sqlmodel import Session
from repositories import users as user_repository
from models.events import Event
from repositories import events as event_repository

from auth.hash_password import HashPassword
from auth.session import login_user, logout_user, get_login_user, LoginUserDep, RequiredUserDep

from routes.templating import templates

user_router = APIRouter()

hash_password = HashPassword()

# user_router = APIRouter(prefix="/user", tags=["User"])

# users = {}      # {email:User}

SessionDep = Annotated[Session, Depends(get_session)]

def redirect(url:str) -> RedirectResponse:
    return RedirectResponse(url, status_code=status.HTTP_303_SEE_OTHER)

@user_router.get("/signup")
def signup_form(request:Request):
    return templates.TemplateResponse(request, "users/signup.html")

# API 응답 처리 방식
# @user_router.post("/signup", status_code=status.HTTP_201_CREATED)
# def signup_new_user(data: UserCreate, session:SessionDep) -> dict:
    
#     #동일 사용자가 존재하면 중복X DB에서 email로 조회
#     user_exist = user_repository.get_user_by_email(session, data.email)
#     if user_exist:
#         raise HTTPException(status_code=status.HTTP_409_CONFLICT,
#                             detail="이미 가입된 이메일입니다.")
    
#     # 중복 없으면 가입 진행(저장)
#     user = user_repository.create_user(session, data.email, data.password)
#     # 가입된 user 정보 사용가능(선택)

#     return {"message":"가입 성공"}

# 회원가입처리 및 화면 응답 형태
@user_router.post("/signup")
def signup_new_user(request:Request, session:SessionDep,
                    data:Annotated[UserCreate, Form()]):

    # data.email
    # data.password
    
    #동일 사용자가 존재하면 중복X DB에서 email로 조회
    user_exist = user_repository.get_user_by_email(session, data.email)
    if user_exist:
        return templates.TemplateResponse(request, "users/signup.html",
                                        context={"email":data.email, "error":"존재하는 ID입니다."},
                                        status_code=status.HTTP_409_CONFLICT)
    # 입력한 email을 유지하고 중복이라고 보냄

    # 중복 없으면 가입 진행(저장)
    # user = user_repository.create_user(session, data.email, data.password)
    user = user_repository.create_user(session, data.email, hash_password.create_hash(data.password))
    # 비밀번호 암호화

    # 가입된 user 정보 사용가능(선택)

    # PRG   Post Redirect Get
    # return {"message":"가입 성공"}
    # return RedirectResponse("/user/login", status_code=status.HTTP_303_SEE_OTHER)
    return redirect("/user/login")

# prefix    /user
@user_router.get("/login")
def login_form(request:Request):
    return templates.TemplateResponse(request, "users/login.html")

@user_router.post("/login")
def login(request:Request, session:SessionDep,
        user: Annotated[UserSignIn, Form()]):
    # 이메일 존재여부
    user_exist = user_repository.get_user_by_email(session, user.email)
    if user_exist is None:
        return templates.TemplateResponse(request, "users/login.html",
                                        context={"email":user.email, "error":"이메일 또는 비밀번호가 틀렸습니다"})

    # user_exist.password 암호화된 비밀번호
    # user.password 사용자가 입력한 평문 비밀번호
    is_success= hash_password.verify_hash(user.password, user_exist.password)
    if not is_success:
        return templates.TemplateResponse(request, "users/login.html",
                                            context={"email":user.email, "error":"이메일 또는 비밀번호가 틀렸습니다"})

    # 로그인 성공
    # 세션영역에 로그인한 사용자의 정보를 저장
    login_user(request, user_exist)
    return redirect("/user/mypage")



# 로그인 API 처리 방식
@user_router.post("/signin")
def signin_user(user: UserSignIn, session:SessionDep) -> dict:

    # 이메일 존재여부
    user_exist = user_repository.get_user_by_email(session, user.email)
    if user_exist is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="존재하지 않는 사용자입니다.")
    
    # 비밀번호 일치 여부
    if user_exist.password != user.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                            detail="잘못된 로그인 정보입니다.")
        
    return {"message":"로그인 성공"}

@user_router.get("/{user_id}/events")
def get_user_events(session:SessionDep, user_id:int) -> list[Event]:
    if user_repository.get_user(session, user_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                            detail="존재하지 않는 사용자입니다.")
    event_list = event_repository.get_events_by_creator_id(session, user_id)
    return event_list

## 문제4) 회원 목록 (비밀번호 숨기기)
# - models/users.py 에 `UserOut` (id, email) 모델
# - `GET /user/` : `SELECT id, email FROM users` → `list[UserOut]`
# (ORM 버전은 전부 읽고 응답 모델이 걸렀지만, SQL 은 처음부터 필요한 컬럼만)
# @user_router.get("/", response_model=list[UserOut])
@user_router.get("/")
def get_all_users(session:SessionDep) -> list[UserOut]:
    user_list = user_repository.get_users(session)
    return user_list

## 문제5) 이벤트 수 통계
# `GET /user/stats` : 회원별 이벤트 수 `[{"email": "a@b.com", "count": 2}, ...]`
# - 이벤트가 없는 회원도 0 으로 나오게 `LEFT JOIN` + `GROUP BY` (문제1 의 3번 SQL)
# - 응답 모델 `UserStat` (email, count)
@user_router.get("/stats")
def user_stats(session:SessionDep):
    user_stat = user_repository.get_user_stats(session)
    return user_stat

@user_router.get("/mypage")
# def mypage(request:Request, session:SessionDep, user:LoginUserDep):   # user 정보를 획득하는 단계까지만
def mypage(request:Request, session:SessionDep, user:RequiredUserDep):
    
    # print(request.session["email"])
    # print(request.session["user_id"])

    '''
    user_id = request.session.get("user_id")

    if user_id is None:
        return redirect("/user/login")
    user = user_repository.get_user(session, user_id)
    '''

    # RequiredUserDep 내부에서 user찾기, 없으면 raise Exception 처리가 포홤됨
    # user = get_login_user(request, session)
    # if user is None:
    #     return redirect("/user/login")
    
    # events = event_repository.get_events_by_creator_id(session, user_id)
    events = event_repository.get_events_by_creator_id(session, user.id)

    # mypage 사용자 정보 + 그 사용자가 등록한 이벤트 목록
    return templates.TemplateResponse(request, "users/mypage.html", context={"user":user, "events":events})

@user_router.post("/logout")
def logout(request:Request):
    logout_user(request)
    return redirect("/user/signup")