
'''
GET /event/         전체조회
GET /event/{id}     단건조회
POST /event/new     생성
DELETE /event/{id}  단건삭제
DELETE /event/      전체삭제
'''

from typing import Annotated
from fastapi import APIRouter, HTTPException, status, Query
from models.events import Event, EventUpdate

from routes.users import users

event_router = APIRouter()

events: list[Event] = []

## 문제2) 목록 필터
# `GET /event/?location=Google Meet&limit=2` : location(생략 가능)이 같은 이벤트만,
# 최대 limit 개 (기본 10, 1~100)

# response_model 지정
# -> 응답 타입 list[Event]  모델로 응답시 fastapi 가 json 포맷 변환해서 반환
# @event_router.get("/")
# def get_all_events() -> list[Event]:
#     return events
@event_router.get("/")
def get_all_events(location:str | None = None,
                    limit:Annotated[int, Query(ge=1, le=100)] = 10) -> list[Event]:

    # result = events if location is None else [event for event in events if event.location == location]
    # 한줄로도 가능

    if location is None :
        return events[:limit]
    
    result = [event for event in events if event.location == location]
    return result[:limit]

## 문제1) 태그 검색
# `GET /event/search?tag=python` : tags 에 python 이 들어있는 이벤트 목록
# (※ `/event/{id}` 보다 먼저 등록)
@event_router.get("/search")
def search_events(tag:str) -> list[Event]:
    result = [event for event in events if tag in event.tags]
    # list[Event]
    return result


# prefix="/event"
@event_router.get("/{id}")
def get_event(id:int) -> Event:
    for event in events:
        if event.id == id:
            return event
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")

## 문제4) 내가 만든 이벤트
# - `POST /event/new?email=회원이메일` : 이벤트를 만들면서 그 회원의 events 에도 추가하세요
# - 없는 회원이면 404
# - routes/users.py 의 `users` 딕셔너리를 import 해서 사용 (`from routes.users import users`)


@event_router.post("/new", status_code=status.HTTP_201_CREATED)
def create_event(event: Event, email:str) -> dict:

    if email not in users:     # 문제 4
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="사용자 정보가 없습니다")
    
    for e in events:
        if e.id == event.id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="이벤트 id 중복. 이미 존재합니다.")
    
    events.append(event)

    # 그 회원의 events에도 추가
    if users[email].events is None:
        users[email].events = []
    users[email].events.append(event)   # User
    # events = None 이면 append가 안되므로 if문 사용하여 빈 배열로 초기화
    return {"message":"이벤트 등록 성공"}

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


@event_router.put('/{id}')
def update_event(id:int, body:EventUpdate ) -> Event:
    
    #find_event(id) ... -> Exception
    
    for event in events:
        if event.id == id:  #수정할 대상 이벤트 찾기
            
            #수정할 데이터 body  .items() 반복문  key, value
            for key, value in (body.model_dump(exclude_unset=True)).items():
                setattr(event, key, value)  # 해당 event 대상의 key 에 value 를 세팅한다 (일부 속성만 수정)
            
            #수정이 반영된 event 
            return event  # -> Event:
    
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")