# models/events.py  
# 이벤트 처리와 관련된 모델


from pydantic import BaseModel


class Event(BaseModel):
    id: int
    title: str              # 이벤트 제목
    image: str              # 이미지 주소
    description: str        # 설명
    tags: list[str]         # 태그 목록
    location: str           # 장소 (온라인이면 Google Meet, Zoom ...)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "title": "FastAPI Book Launch",
                    "image": "https://linktomyimage.com/image.png",
                    "description": "We will be discussing the contents of the FastAPI book in this event. Ensure to come with your own copy to win gifts!",
                    "tags": ["python", "fastapi", "book", "launch"],
                    "location": "Google Meet",
                }
            ]
        }
    }

## 문제1) models/events.py
# 수정할 때 받을 모델 `EventUpdate` 를 만드세요.
# - title, image, description, tags, location 모두 **생략 가능** (Optional, 기본값 None)
# - 바꾸고 싶은 값만 보내면 그 값만 바뀌게 할 것

class EventUpdate(BaseModel):
    title: str | None = None    
    image: str | None = None                 
    description: str | None = None            
    tags: list[str] | None = None             
    location: str | None = None               