'''
회원 화면 라우트 : 화면(Jinja) ↔ 서버 ↔ DB
참고 예시 : book-web/routes/books.py

[조건1] GET /members        목록 화면              ← 완성
아래 주소는 예시입니다. 자유롭게 바꿔도 됩니다.
[조건2] GET  /members/{member_id}          상세 화면
[조건3] GET  /members/new                  추가 화면 (빈 form)
        POST /members/new                  추가 처리 → 이동
[조건4] GET  /members/{member_id}/edit     수정 화면 (값이 채워진 form)
        POST /members/{member_id}/edit     수정 처리 → 이동
[조건5] POST /members/{member_id}/delete   삭제 처리 → 목록으로 이동

※ HTML form 은 GET, POST 만 보낼 수 있다 → 수정/삭제도 POST
※ POST 처리 뒤에는 RedirectResponse(url, status_code=303) 로 이동 (PRG 패턴)
※ /members/new 는 /members/{member_id} 보다 위에 만들기
'''

from pathlib import Path as FilePath
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status   # Form, HTTPException, status : 조건2~5 에서 사용
from fastapi.responses import RedirectResponse                                 # POST 처리 뒤 이동
from fastapi.templating import Jinja2Templates
from sqlmodel import Session

from database.connection import get_session
from models.members import MemberForm          # 조건3, 4 에서 form 데이터를 받을 모델
from repositories import members as member_repository

member_router = APIRouter()

# routes 폴더의 한 단계 위(member-web)에 있는 templates 폴더
templates = Jinja2Templates(directory=FilePath(__file__).parent.parent / "templates")

SessionDep = Annotated[Session, Depends(get_session)]


# [조건1] 목록 : 화면 요청 → DB 조회 → 템플릿에 넘겨서 HTML 응답
@member_router.get("/members")
def member_list(request: Request, session: SessionDep):
        members = member_repository.get_members(session)                                        # ① 서버 → DB
        return templates.TemplateResponse(request, "members/list.html", {"members": members})   # ② 서버 → 화면


# TODO [조건3] 추가 화면, 추가 처리
@member_router.get("/members/new")
def new_member(reqest: Request, session: SessionDep):
        return templates.TemplateResponse(reqest, "members/from.html", {"member": None})

@member_router.post("/members/new")
def create_member(session: SessionDep, form: Annotated[MemberForm, Form()]):
        member_repository.create_member(session, form)
        return RedirectResponse(url="/members/from", status_code=303)


# TODO [조건2] 상세
@member_router.get("/members/{member_id}")
def detail_member(request: Request, member_id:int, session: SessionDep):
        member = member_repository.get_member(session, member_id)
        return templates.TemplateResponse(request, "members/detail.html", {"member": member})


# TODO [조건4] 수정 화면, 수정 처리
@member_router.get("/members/{member_id}/edit")
def edit_member(request: Request, member_id:int, session:SessionDep):
        member = member_repository.get_member(session, member_id)
        if member is None:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="회원정보가 없습니다")
        return templates.TemplateResponse(request, "members/form.html", {"member": member})

# TODO [조건5] 삭제 처리
