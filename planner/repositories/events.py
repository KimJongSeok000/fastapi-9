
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
def get_events(session:Session, location:str | None = None, skip:int = 0, limit:int = 10) -> list[Event]:
    sql = f'SELECT {EVENT_COLUMNS} FROM event '
    params:dict = {"skip":skip, "limit":limit, "location":location}
    if location is not None:
        sql += " WHERE location = :location "
        params["location"] = location   # params dict key value 추가

    sql += " ORDER BY id OFFSET :skip LIMIT :limit"

    rows = session.exec(text(sql), params=params).mappings().all()

    result = [Event.model_validate(row) for row in rows]
    return result

# ## 문제2) 이벤트 목록 필터
# `GET /event/?location=Zoom&skip=0&limit=10`
# - `queries/events.py` 의 `get_events(session, location, skip, limit)` 를 SQL 로
# - location(생략 가능) 이 있을 때만 `WHERE location = :location` 을 붙인다
# - `ORDER BY id OFFSET :skip LIMIT :limit` (라우트에서 limit 1~100 검증 : `Query(ge=1, le=100)`)
# - 힌트 : SQL 문자열은 조건에 따라 이어 붙이되, **값은 항상 `:이름` + params dict** 로


def search_events(session:Session, keyword:str) -> list[Event]:
    rows = session.exec(text(f"SELECT {EVENT_COLUMNS} FROM event WHERE title LIKE '%' || :keyword || '%' ORDER BY id"),
                            params={"keyword":keyword}).mappings().all()
    # rows = session.exec(text(f'SELECT {EVENT_COLUMNS} FROM event WHERE title LIKE :keyword ORDER BY id'),
    #                             params={"keyword":f'%{keyword}%'}).mappings().all()

    result = [Event.model_validate(row) for row in rows]
    return result

## 문제3) 제목 검색
# `GET /event/search?keyword=Fast` : 제목에 keyword 가 들어간 이벤트
# - `WHERE title LIKE '%' || :keyword || '%'` (또는 값 쪽에서 `f"%{keyword}%"`)
# - `/event/{id}` 보다 먼저 등록 (아니면 "search" 를 id 로 읽으려다 422)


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