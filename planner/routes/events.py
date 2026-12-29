
'''
GET /event/         전체조회
GET /event/{id}     단건조회
POST /event/new     생성
DELETE /event/{id}  단건삭제
DELETE /event/      전체삭제
'''


from fastapi import APIRouter, HTTPException, status, Depends
from models.events import Event, EventCreate
from sqlmodel import Session
from database.connection import get_session
from repositories import events as event_reposirory
from typing import Annotated

event_router = APIRouter()

# events: list[Event] = []

SessionDep = Annotated[Session, Depends(get_session)]

# response_model 지정
# -> 응답 타입 list[Event]  모델로 응답시 fastapi 가 json 포맷 변환해서 반환
@event_router.get("/")
# def get_all_events(session: Annotated[Session, Depends(get_session)]) -> list[Event]:
def get_all_events(session: SessionDep) -> list[Event]:
    return event_reposirory.get_events(session)
    # result = event_reposirory.get_events(session)
    # return result

# prefix="/event"
@event_router.get("/{id}")
def get_event(id:int, session: SessionDep) -> Event:
    event = event_reposirory.get_event(session, id)
    if event is not None:
        return event
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")
    
@event_router.post("/new", status_code=status.HTTP_201_CREATED)
def create_event(event: EventCreate, session: SessionDep) -> dict:
    new_event = event_reposirory.create_event(session, event)
    return {"message":"이벤트 등록 성공", "new_event_id":new_event.id}

'''
@event_router.delete("/{id}")
def delete_event(id: int) -> dict:
    for event in events:
        if event.id == id:
            events.remove(event)
            return {"message":"이벤트 삭제 성공"}
    
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="이벤트가 존재하지 않습니다")
    
@event_router.delete("/")
def delete_all_events() -> dict:
    events.clear()
    return {"message":"이벤트 전체 삭제 성공"}
'''