
'''
GET /event/         전체조회
GET /event/{id}     단건조회
POST /event/new     생성
DELETE /event/{id}  단건삭제
DELETE /event/      전체삭제
'''


from fastapi import APIRouter, HTTPException, status, Depends, Query
from models.events import Event, EventCreate, EventUpdate
from sqlmodel import Session
from database.connection import get_session
from repositories import events as event_repository
from repositories import users as user_repository
from typing import Annotated

event_router = APIRouter()

# events: list[Event] = []

SessionDep = Annotated[Session, Depends(get_session)]

# response_model 지정
# -> 응답 타입 list[Event]  모델로 응답시 fastapi 가 json 포맷 변환해서 반환
@event_router.get("/")
# def get_all_events(session: Annotated[Session, Depends(get_session)]) -> list[Event]:
def get_all_events(session: SessionDep,
                    location:str | None = None,
                    skip: Annotated[int, Query(ge=0)] = 0,
                    limit: Annotated[int, Query(ge=0, le=100)] = 10) -> list[Event]:
    return event_repository.get_events(session, location, skip, limit)
    # result = event_repository.get_events(session)
    # return result

# ## 문제2) 이벤트 목록 필터
# `GET /event/?location=Zoom&skip=0&limit=10`
# - `queries/events.py` 의 `get_events(session, location, skip, limit)` 를 SQL 로
# - location(생략 가능) 이 있을 때만 `WHERE location = :location` 을 붙인다
# - `ORDER BY id OFFSET :skip LIMIT :limit` (라우트에서 limit 1~100 검증 : `Query(ge=1, le=100)`)
# - 힌트 : SQL 문자열은 조건에 따라 이어 붙이되, **값은 항상 `:이름` + params dict** 로


@event_router.get("/search")
def search_events(session:SessionDep, keyword:str) -> list[Event]:
    event_list = event_repository.search_events(session, keyword)
    return event_list

# ## 문제3) 제목 검색
# `GET /event/search?keyword=Fast` : 제목에 keyword 가 들어간 이벤트
# - `WHERE title LIKE '%' || :keyword || '%'` (또는 값 쪽에서 `f"%{keyword}%"`)
# - `/event/{id}` 보다 먼저 등록 (아니면 "search" 를 id 로 읽으려다 422)

# prefix="/event"
@event_router.get("/{id}")
def get_event(id:int, session: SessionDep) -> Event:
    event = event_repository.get_event(session, id)
    if event is not None:
        return event
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")
    
@event_router.post("/new", status_code=status.HTTP_201_CREATED)
def create_event(event: EventCreate, session: SessionDep) -> dict:
    # event 등록시 creator_id는 users 테이블에 존재하는 사용자pk 검증 후 저장 가능
    if event.creator_id is not None and user_repository.get_user(session, event.creator_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="사용자가 존재하지 않습니다")
    new_event = event_repository.create_event(session, event)
    return {"message":"이벤트 등록 성공", "new_event_id":new_event.id}

@event_router.delete("/{id}")
def delete_event(id: int, session: SessionDep) -> dict:
    result = event_repository.delete_event(session, id)
    if result:
        return {"message":"이벤트 삭제 성공"}
    
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="이벤트가 존재하지 않습니다")
    
@event_router.delete("/")
def delete_all_events(session: SessionDep) -> dict:
    rowcount = event_repository.delete_all_event(session)
    return {"message":"이벤트 전체 삭제 성공", "삭제된 갯수":rowcount}

@event_router.put('/{id}')
def update_event(id:int, body:EventUpdate, session:SessionDep ) -> Event:
    event_data = body.model_dump(exclude_unset=True)
    event = event_repository.update_event(session, id, event_data)
    if event is not None:
        return event #수정이 반영된 event 
    
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")
