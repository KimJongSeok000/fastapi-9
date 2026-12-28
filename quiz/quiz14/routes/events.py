
'''
GET /event/         전체조회
GET /event/{id}     단건조회
POST /event/new     생성
DELETE /event/{id}  단건삭제
DELETE /event/      전체삭제
'''


from fastapi import APIRouter, HTTPException, status
from models.events import Event, EventUpdate

event_router = APIRouter()

events: list[Event] = []


# response_model 지정
# -> 응답 타입 list[Event]  모델로 응답시 fastapi 가 json 포맷 변환해서 반환
@event_router.get("/")
def get_all_events() -> list[Event]:
    return events

# prefix="/event"
@event_router.get("/{id}")
def get_event(id:int) -> Event:
    for event in events:
        if event.id == id:
            return event
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                        detail="이벤트가 존재하지 않습니다")
    
## 문제3)
#`POST /event/new` 에서 같은 id 의 이벤트가 이미 있으면 409 로 응답하세요.

@event_router.post("/new", status_code=status.HTTP_201_CREATED)
def create_event(event: Event) -> dict:
    
    for e in events:
        if e.id == event.id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail="이벤트 id 중복. 이미 존재합니다.")
    
    events.append(event)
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


# ## 문제2) routes/events.py
# `PUT /event/{id}` 를 만드세요.
# - 바디 : EventUpdate
# - 보낸 값만 바꾸기 : `body.model_dump(exclude_unset=True)` 로 보낸 값만 dict 로 꺼내서 
#                       반복문으로 `setattr(event, 키, 값)`
# - 응답 : 수정된 Event
# - 없는 id 면 404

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