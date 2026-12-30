
import json
from sqlmodel import Session, text
from models.events import Event, EventCreate

EVENT_COLUMNS = " id, title, image, description, tags, location, creator_id "

# 수정할 수 있는 컬럼
UPDATABLE_COLUMNS = ("title", "image", "description", "tags", "location")
# updatable

# list[str] -> json 포맷으로 변환하는 함수
def to_json(tags: list[str]) -> str:
    return json.dumps(tags, ensure_ascii=False)    # 한글사용

# event 전체조회
def get_events(session:Session) -> list[Event]:
    rows = session.exec(text(f'SELECT {EVENT_COLUMNS} FROM event ORDER BY id')).mappings().all()
    result = [Event.model_validate(row) for row in rows]
    return result

# 사용자 id 기반으로 보유한 이벤트 목록 조회
def get_events_by_creator_id(session:Session, creator_id:int) -> list[Event]:
    rows = session.exec(text(f'SELECT {EVENT_COLUMNS} FROM event WHERE creator_id = :creator_id ORDER BY id'),
                        params={"creator_id":creator_id}).mappings().all()
    result = [Event.model_validate(row) for row in rows]
    return result

# event 단건조회 key값 기준
def get_event(session:Session, event_id:int) -> Event | None:
    row = session.exec(text(f'SELECT {EVENT_COLUMNS} FROM event WHERE id = :event_id'),
                        params={"event_id":event_id}).mappings().first()
    result = Event.model_validate(row) if row else None
    return result

# event 생성
def create_event(session:Session, item:EventCreate) -> Event:
    row = session.exec(text(f'''
                        INSERT INTO event (title, image, description, tags, location, creator_id)
                        VALUES (:title, :image, :description, :tags, :location, :creator_id)
                        RETURNING {EVENT_COLUMNS}
                    '''),
                                            # 앞에 있는 tags key 값을 덮어씀. item.tags를 json 포멧으로 변환해서 주입
                params={**item.model_dump(), "tags":to_json(item.tags)}).mappings().first()
    # 모델객체 -> dict -> **dict
    session.commit()
    result = Event.model_validate(row)
    return result

# 단건삭제
def delete_event(session:Session, event_id:int) -> bool:
    rowcount = session.exec(text("DELETE FROM event WHERE id=:event_id"), params={"event_id":event_id}).rowcount
    session.commit()
    return rowcount == 1        # rowcount = 1 -> true  rowcount = 0 -> false

# 전체삭제
def delete_all_event(session:Session):
    rowcount = session.exec(text("DELETE FROM event")).rowcount
    session.commit()
    return rowcount

# 이벤트 수정
def update_event(session:Session, event_id:int, data:dict) -> Event | None:

    '''
    {
        "description": "We will be discussing the contents of the FastAPI book in this event. Ensure to come with your own copy to win gifts!",
        "image": "https://linktomyimage.com/image.png"
    }
    '''
    # ("title", "image", "description", "tags", "location")
    # params = {column:data[column] for column in UPDATABLE_COLUMNS if column in data}
    # if column in data을 붙이면 키값이 없을 시 에러, get 함수로 에러없이 가져오기
    params = {column:data.get(column) for column in UPDATABLE_COLUMNS}

    # {"image":"https://linktomyimage.com/image.png",
    # "description": "We will be discussing the contents of the FastAPI book",
    # "tags":None,
    # "location":None,
    # "title":None
    # }

    if params["tags"] is not None:
        params["tags"] = to_json(params["tags"])

    row = session.exec(text(f'''
                UPDATE event
                SET
                    title = COALESCE(:title, title),
                    image = COALESCE(:image, image),
                    description = COALESCE(:description, description),
                    tags = COALESCE(:tags, tags),
                    location = COALESCE(:location, location)
                WHERE
                    id = :event_id
                RETURNING {EVENT_COLUMNS}
                '''), params={**params, "event_id":event_id}).mappings().first()
    session.commit()
    if row is None:
        return None
    event = Event.model_validate(row)
    return event