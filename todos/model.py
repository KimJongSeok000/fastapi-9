
from pydantic import BaseModel

class Todo(BaseModel):
    id:int
    item:str

    # 문서(/docs)에 보여줄 데이터 예시
    # 속성 설정
    model_config = {
        "json_schema_extra":{
            "example":[
                {"id":3, "item":"BE테스트"}
            ]
        }
    }

# 수정 요청시 데이터를 받을 바디 : item만
class TodoItem(BaseModel):
    item : str
    
    model_config = {
        "json_schema_extra":{
            "example":[
                {"item":"요청시 item 이름 작성"}
            ]
        }
    }

class Item(BaseModel):
    item:str
    status:str

class TodoNested(BaseModel):
    id:int
    item:Item