
# 로그인 처리 세선 관리

from fastapi import Request, Depends
from models.users import User

from database.connection import get_session
from repositories import users as user_repository
from sqlmodel import Session
from typing import Annotated

SESSION_USER_ID = "user_id"
SESSION_EMAIL = "email"

# 로그인 : 세선에 사용자 정보 저장

def login_user(request:Request, user:User) -> None:
    request.session.clear() # 세션 초기화(청소)
    request.session[SESSION_USER_ID] = user.id
    request.session[SESSION_EMAIL] = user.email

def logout_user(request:Request) -> None:
    request.session.clear()

def get_login_user_id(request:Request) -> int | None:
    id = request.session.get(SESSION_USER_ID)
    return id   #로그인 되어있으면 id, 없으면 None

# SessionDep = session:Annotated[Session, Depends(get_session)]

def get_login_user(request:Request, session:Annotated[Session, Depends(get_session)]) -> User | None:
    id = request.session.get(SESSION_USER_ID)
    if id is None:
        return None

    # id로 계정정보를 찾아서 User return
    user = user_repository.get_user(session, id)

    # db에 해당 user 정보가 없다? 삭제됐다.
    # stats 변수    1이면 정상 2면 휴면 3이면 탈퇴 4는 정지식으로 지정하는편(실무에서)
    # select * from users where id = :id AND stats = 1

    if user is None:    # 로그인 세션에 저장해놨는데 그 사이에 탈퇴해서 삭제됨
        request.session.clear()
    return user

LoginUserDep = Annotated[User | None, Depends(get_login_user)]

# 로그인이 필요한데, 로그인이 안되어있다는 오류
class LoginRequiredError(Exception):
    def __init__(self, url:str):
        self.url = url 

def login_required(request:Request, user:LoginUserDep) -> User:
    if user is None:
        raise LoginRequiredError(request.url.path)
    return user

RequiredUserDep = Annotated[User, Depends(login_required)]