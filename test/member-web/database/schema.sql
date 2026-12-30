-- 회원 테이블 (member)
CREATE TABLE IF NOT EXISTS member (
    id     SERIAL PRIMARY KEY,
    name   VARCHAR NOT NULL,
    email  VARCHAR NOT NULL UNIQUE,      -- 이메일 중복 불가
    phone  VARCHAR                       -- 선택 입력 (NULL 가능)
);

-- 처음 실행할 때만 예시 데이터 넣기 (테이블이 비어 있을 때만)
INSERT INTO member (name, email, phone)
SELECT * FROM (VALUES
    ('홍길동', 'hong@example.com', '010-1111-2222'),
    ('김철수', 'kim@example.com', '010-3333-4444'),
    ('이영희', 'lee@example.com', NULL)
) AS seed(name, email, phone)
WHERE NOT EXISTS (SELECT 1 FROM member);
