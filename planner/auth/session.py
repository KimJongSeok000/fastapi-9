
# 로그인 처리 세선 관리

from fastapi import Request
from models.users import User

SESSION_USER_ID = "user_id"
SESSION_EMAIL = "email"

# 로그인 : 세선에 사용자 정보 저장

def login_user(request:Request, user:User) -> None:
    request.session.clear() # 세션 초기화(청소)
    request.session[SESSION_USER_ID] = user.id
    request.session[SESSION_EMAIL] = user.email

def logout_user(request:Request) -> None:
    request.session.clear()

