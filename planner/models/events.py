# models/events.py  
# 이벤트 처리와 관련된 모델


from pydantic import BaseModel

from sqlmodel import SQLModel

# ORM 연동
# text Query 작성 연동

# SQLModel   -   BaseModel을 상속받음


class EventBase(SQLModel):
    title: str              # 이벤트 제목
    image: str              # 이미지 주소
    description: str        # 설명
    tags: list[str]         # 태그 목록
    location: str           # 장소 (온라인이면 Google Meet, Zoom ...)

# id 없는 공통필드 -> EventBase

# 공통필드 + id -> DB event 테이블의 한 행
# class Event(EventBase, table=True):
class Event(EventBase):
    id: int
    creator_id: int | None = None


# 웹 생성 요청 바디
class EventCreate(EventBase):
    creator_id: int | None = None   # 추후에는 입력말고 자동지정. 임시사용

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "FastAPI Book Launch",
                    "image": "https://linktomyimage.com/image.png",
                    "description": "We will be discussing the contents of the FastAPI book in this event. Ensure to come with your own copy to win gifts!",
                    "tags": ["python", "fastapi", "book", "launch"],
                    "location": "Google Meet",
                }
            ]
        }
    }

# 수정 요청 바디 모델
class EventUpdate(SQLModel):
    title: str | None = None
    image: str | None = None
    description: str | None = None
    tags: list[str] | None = None
    location: str | None = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "title 수정",
                }
            ]
        }
    }
    