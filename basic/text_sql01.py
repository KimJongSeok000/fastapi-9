
# python fastapi 서버 -> localhost Postgresql 서버

# [DB 사전 준비]
# Postgresql 연습용 practice DB 만들기
# 로그인 -> Databases -> 우클릭 -> Create -> practice DB 생성

# 실행  python basic/text_sql01.py

from pydantic import BaseModel, Field, ValidationError
from sqlmodel import Session, create_engine, text

DATABASE_URL = "postgresql+psycopg://postgres:1234@localhost:5432/practice"

# 1. DB 연결 엔진 생상

engine = create_engine(DATABASE_URL, echo=True)     # DB 연동
                                                    # echo=True 실행하는 내용 출력

# 2. 테이블 생성 CREATE_TABLE

def create_tables():
    with Session(engine) as session:    # 이 블록 실행 후 session 자동 해지
        # session.execute(text("DROP TABLE IF EXISTS event"))
        session.exec(text("DROP TABLE IF EXISTS event"))
        session.exec(text("""
                        CREATE TABLE event (
                            id          SERIAL PRIMARY KEY,
                            title       VARCHAR NOT NULL,
                            image       VARCHAR NOT NULL,
                            description VARCHAR NOT NULL,
                            location    VARCHAR NOT NULL,
                            max_people  INTEGER NOT NULL DEFAULT 10 CHECK (max_people >= 1)
                        )
                        """))
        session.commit()    # commit 확정

# 3. 행 데이터 Insert
def create_events():
    insert = text("""
        INSERT INTO event (title, image, description, location)
        VALUES (:title, :image, :description, :location)
        RETURNING id
    """)

    # RETURNING id 저장하면서 자동으로 생성된 id PK 값을 돌려받는다
    # exec() 함수 실행시, params={딕셔너리} 매개변수를 전달
    with Session(engine) as session:            # with : 끝나면 세션을 자동으로 닫는다
        id1 = session.exec(insert,
                            params={"title": "FastAPI 세미나", "image": "https://img.png",
                                    "description": "FastAPI 입문", "location": "Google Meet"}).scalar_one()
        # max_people 을 넣을 때는 컬럼을 적어준다 (안 적으면 DEFAULT 10)
        id2 = session.exec(
            text("""
                INSERT INTO event (title, image, description, location, max_people)
                VALUES (:title, :image, :description, :location, :max_people)
                RETURNING id
            """),
            params={"title": "파이썬 스터디", "image": "https://img2.png", "description": "매주 토요일",
            "location": "강남", "max_people": 5},
        ).scalar_one()
        session.commit()                        # 실제로 DB 에 저장 (COMMIT)
        print("저장 후 id :", id1, id2)

# 4. 데이터 조회 select

# 조회 결과를 담을 모델
class Event(BaseModel):
    id: int
    title: str
    image: str
    description: str
    location: str
    max_people: int = Field(default=10, ge=1)

def read_event():

    event_list:list[Event] = []

    with Session(engine) as session:
        result = session.exec(text("SELECT id, title, image, description, location, max_people FROM event ORDER BY id"))
        # print(result.mappings())
        for row in result.mappings():
            print(row) # select 테이블 조회 데이터를 dict 형태로 보유
            # dict -> Model 변경
            event = Event.model_validate(row)
            print(event.id, event.title, event.max_people)

            event_list.append(event)

    print(event_list)

# 5. 검증, 예외
    
def validate_example():
    # 1) pydantic 모델 객체 생성시 검증
    try:
        Event(id=3, title="검증", image="", description="", location="", max_people=0)
    except ValidationError as e :
        print(e.errors()[0]["msg"])

    # 2) DB에 저장시, DB에서도 예외 발생
    with Session(engine) as session:            # with : 끝나면 세션을 자동으로 닫는다
        try:
            session.exec(
                text("""
                    INSERT INTO event (title, image, description, location, max_people)
                    VALUES ('타이틀', '이미지', 'des', 'location', 0)
                """)
            )
            session.commit()    # 확정
        except Exception as e:
            session.rollback()  # 복구  트랜젝션 단위로 실패할 경우 전부 취소
            print(type(e).__name__)


if __name__ == "__main__":
    create_tables()
    create_events()
    read_event()
    validate_example()