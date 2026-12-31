
# 연결 경로값 직접작성
# .env 환경변수 파일에 별도로 저장 -> 활용

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlmodel import Session, create_engine, text

class Settings(BaseSettings):
    # .env 파일 기반으로 환경변수 활용
    # 초기 설정값 셋팅
    DATABASE_URL:str="postgresql+psycopg://postgres:1234@localhost:5432/practice"
    SESSION_SECRET_KEY:str="change-this-session-secret-key-0123456789abcdef"
    DB_ECHO:bool=True

    model_config = SettingsConfigDict(env_file=".env")
    # .env 파일 참고해서 값 세팅

settings = Settings()

                        # settings 설정된 DB 접근경로
engine_url = create_engine(settings.DATABASE_URL, echo=settings.DB_ECHO)

# 외부에서 engine을 가져가서 개별적으로 세션을 만들어서 사용이 아니라
# 요청이 오면 세션을 만들어서 넘겨주고, 응답후 닫기
def get_session():
    with Session(engine_url) as session:
        yield session
        # yield : 여기까지 실행하고 이 값을 넘겨준 뒤, 요청(사용)이 끝나면 with 블록 끝나면서 닫힘

# 다른 라우트에서 session: Annotated[Session, Depends(get_session)]

# session 사용 후 commit | rollback 수행
