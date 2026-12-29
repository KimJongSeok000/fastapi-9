
from pydantic import BaseModel, Field, ValidationError
from sqlmodel import Session, create_engine, text
from sqlalchemy import bindparam

DATABASE_URL = "postgresql+psycopg://postgres:1234@localhost:5432/practice"

# 1. DB 연결 엔진 생상
engine = create_engine(DATABASE_URL, echo=True)     # DB 연동

# 여러가지 sql을 사용하는 케이스

# 조회 결과를 담을 모델
class Event(BaseModel):
    id: int
    title: str
    location: str
    max_people: int = 10

COLUMNS = " id, title, location, max_people "
    # 앞뒤 공백 없으면 앞에나 뒤에오는 것과 붙어써져 잘못 인식하는것 방지

def setup():
    with Session(engine) as session:
        session.exec(text("DROP TABLE IF EXISTS event"))
        session.exec(text("""
            CREATE TABLE event (
                id         SERIAL PRIMARY KEY,
                title      VARCHAR NOT NULL,
                location   VARCHAR NOT NULL,
                max_people INTEGER NOT NULL DEFAULT 10
            )
        """))

        # dict로 이루어진 list를 파라미터로 전달시, 각 파라미터 값으로 insert 쿼리 여러번 반복실행
        session.exec(
            text("INSERT INTO event (title, location, max_people) VALUES (:title, :location, :max_people)"),
            params=[
                {"title": "FastAPI 세미나", "location": "Google Meet", "max_people": 100},
                {"title": "파이썬 스터디", "location": "강남", "max_people": 5},
                {"title": "DB 스터디", "location": "강남", "max_people": 8},
                {"title": "AI 해커톤", "location": "판교", "max_people": 50},
                {"title": "SQL 특강", "location": "Zoom", "max_people": 30},
            ],
        )
        session.commit()


def get_event(session:Session, event_id:int) -> Event|None:
    row = session.exec(text(f"SELECT {COLUMNS} FROM event WHERE id = :id"),
                                                params={"id":event_id}).mappings().first()
    event = Event.model_validate(row) if row else None
    return event


def read():
    with Session(engine) as session:
        # 1. PK 기본키로 조회
        # row = session.exec(text(f"SELECT {COLUMNS} FROM event WHERE id = :id"),
        #                                     params={"id":1}).mappings().first()
        # event = Event.model_validate(row)
        # print(event)

        # row = session.exec(text(f"SELECT {COLUMNS} FROM event WHERE id = :id"),
        #                                     params={"id":9}).mappings().first()
        # # if row is not None:
        # event = Event.model_validate(row) if row else None
        # print(event)
        e1 = get_event(session, 1)
        e2 = get_event(session, 2)
        print(e1, e2)

        # 2. 잔체조회
        rows = session.exec(text(f"SELECT {COLUMNS} FROM event ORDER BY id")).mappings().all()
        # for row in rows:
        #     Event.model_validate(row)
        #     list.append...
        events = [Event.model_validate(row) for row in rows]
        print("전체조회 이벤트 갯수 :", len(events))
        print(events)

        # 3. 조건 검색 WHERE
        rows = session.exec(text(f"SELECT {COLUMNS} FROM event WHERE location = :location"),
                                                        params={"location":"강남"}).mappings().all()
        for row in rows:
            print("3 where 조회 :", row)

        # 4. 조건 검색을 여러개 AND
        rows = session.exec(text(f"SELECT title FROM event WHERE location = :location AND max_people >= :min"),
                                                                params={"location":"강남", "min":6}).scalars().all()
                                                                        # scalars() 첫 컬럼의 값만 : 'DB 스터디'
                                                                        # mappings() 키값 : {'title':'DB 스터디'}
        print("4 where AND 조회 :", rows)

        # 5. LIKE, In
        rows = session.exec(text(f"SELECT title FROM event WHERE title LIKE :pattern"),
                                                                        params={"pattern":"%스터디%"}).scalars().all()
        print("5 LIKE 조회 :", rows)

        rows = session.exec(text(f"SELECT title FROM event WHERE location IN :locations").bindparams(bindparam("locations", expanding=True)),
                                                                        params={"locations":["강남", "판교"]}).scalars().all()
        print("5 IN 조회 :", rows)

        # 6. 정렬, 개수 제한(페이징)
        rows = session.exec(text(f"SELECT title, max_people FROM event ORDER BY max_people desc LIMIT :limit OFFSET :skip"),
                                                                        params={"limit":3, "skip":1}).mappings().all()
        print("6 정렬, 개수 제한 조회 :", rows)

        # 7. .first()   첫 행 한개만 조회, 없으면 None
        #    .one()     한개만 조회, 1개가 아니면 오류
        rows = session.exec(text(f"SELECT {COLUMNS} FROM event WHERE location = :location"),
                                                                params={"location":"강남"}).mappings().first()
        print("7 first one 조회 :", rows)

        # 8. 집계 :CUNT, SUM, GROUP BY
        count = session.exec(text("select count(*) from event")).scalar_one()   # 값 한개만
        print(count)

        rows = session.exec(text(f"""select
                        location, count(*), sum(max_people)
                        from event group by location""")).mappings().all()
        print(rows)

def update():
    # update ... set ... where ...
    # RETURNING 컬럼... 업데이트 결과를 바로 리턴
    with Session(engine) as session:
        row = session.exec(text(f'UPDATE event SET max_people = :max_people WHERE id = :id RETURNING {COLUMNS}'),
                            params={"max_people":33, "id":2}).mappings().first()
        session.commit() # 변경사항 확정
        print(row)

        # SET max_people = 33, title='주말스터디'
        data = {"location":"역삼", "max_people":12}

        # location='역삼' max_people = 12
        # location= :location, max_people = :max_people
        sets = ", ".join(f'{column} = :{column}' for column in data)
        print(sets)

        rowcount = session.exec(text(f'UPDATE event SET {sets} WHERE id = :id'), params={**data, "id":3}).rowcount
        print(rowcount)     # 변경된 행의 갯수 확인
        # if rowcount == 0: # 변경된 행이 없으면이라는 식으로 사용 가능
        # **data = "location":"역삼", "max_people":12
        session.commit()

        print(get_event(session, 3))

def delete():
    with Session(engine) as session:
        result = session.exec(text("DELETE FROM event WHERE id = :id"), params={"id":5})
        session.commit() # 삭제확정
        print("삭제된 행의 수 :", result.rowcount)      # 삭제된 행이 없으면 결과 0

def rollback_example():
    with Session(engine) as session:
            result = session.exec(text("DELETE FROM event WHERE id = :id"), params={"id":3})
            session.rollback() # 삭제X

            print("rollback 삭제된 행의 수 :", result.rowcount)      # 삭제된 행이 없으면 결과 0

def injection_example():
    # keyword = "DB 스터디"
    keyword = "' OR '1' = '1"
    with Session(engine) as session:
        bad = session.exec(text(f"select COUNT(*) from event WHERE title = '{keyword}'")).scalar_one()
        good = session.exec(text(f"select COUNT(*) from event WHERE title = :title"), params={"title":keyword}).scalar_one()
        print(bad, good)


if __name__ == "__main__":
    # setup()
    read()
    update()
    delete()
    rollback_example()
    injection_example()