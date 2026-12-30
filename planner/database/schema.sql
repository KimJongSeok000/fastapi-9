-- 사용자 (user 는 PostgreSQL 예약어 → users)
CREATE TABLE IF NOT EXISTS users (
    id       SERIAL PRIMARY KEY,                
    email    VARCHAR NOT NULL,
    password VARCHAR NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users (email);   -- 이메일 중복 불가 + 검색용 인덱스

-- 이벤트
CREATE TABLE IF NOT EXISTS event (
    id          SERIAL PRIMARY KEY,
    title       VARCHAR NOT NULL,
    image       VARCHAR NOT NULL,
    description VARCHAR NOT NULL,
    tags        JSON,                           -- ["python", "fastapi"] 리스트를 JSON 으로
    location    VARCHAR NOT NULL,
    creator_id  INTEGER REFERENCES users (id)
);
-- 사용자 1명 -> 이벤트 N개     1:N 관계