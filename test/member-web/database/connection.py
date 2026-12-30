# DB 연결 설정 (planner/database/connection.py 와 같은 구조)

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlmodel import Session, create_engine, text


class Settings(BaseSettings):
    # .env 파일에 DATABASE_URL 이 있으면 그 값, 없으면 아래 기본값
    DATABASE_URL: str = "postgresql+psycopg://postgres:1234@localhost:5432/practice"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

engine_url = create_engine(settings.DATABASE_URL, echo=True)     # 실행되는 SQL 을 터미널에 출력


# 서버 시작할 때 한 번 실행 : schema.sql 로 테이블 만들기 (main.py 의 lifespan 에서 호출)
#   CREATE TABLE IF NOT EXISTS 라서 여러 번 실행해도 데이터는 그대로
def create_tables():
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with Session(engine_url) as session:
        session.exec(text(sql))
        session.commit()


# 요청이 오면 세션을 만들어서 라우트에 넘겨주고, 응답이 끝나면 닫기
#   라우트에서 session: SessionDep (= Annotated[Session, Depends(get_session)]) 으로 받는다
def get_session():
    with Session(engine_url) as session:
        yield session
