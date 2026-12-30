
# FastAPI 퀴즈17 - SQL 직접 작성 버전 (pgAdmin 으로 데이터 확인, 기능 추가)

퀴즈 17. 현재 planner 에 그대로 적용

실행 : `cd planner` → `uvicorn main:app --reload` (planner DB 사용)

## 문제1) pgAdmin 에서 확인
/docs 에서 회원 2명, 이벤트 4개(`creator_id` 를 넣어서 회원별 2개씩)를 만든 뒤 pgAdmin Query Tool 로 확인하세요.
1. users, event 테이블 전체 조회
2. 이벤트 제목과 만든 사람 이메일을 함께 조회 (JOIN)
3. 회원별 이벤트 수 (GROUP BY)
4. tags 에 python 이 들어있는 이벤트

## 문제2) 이벤트 목록 필터
`GET /event/?location=Zoom&skip=0&limit=10`
- `queries/events.py` 의 `get_events(session, location, skip, limit)` 를 SQL 로
- location(생략 가능) 이 있을 때만 `WHERE location = :location` 을 붙인다
- `ORDER BY id OFFSET :skip LIMIT :limit` (라우트에서 limit 1~100 검증 : `Query(ge=1, le=100)`)
- 힌트 : SQL 문자열은 조건에 따라 이어 붙이되, **값은 항상 `:이름` + params dict** 로

## 문제3) 제목 검색
`GET /event/search?keyword=Fast` : 제목에 keyword 가 들어간 이벤트
- `WHERE title LIKE '%' || :keyword || '%'` (또는 값 쪽에서 `f"%{keyword}%"`)
- `/event/{id}` 보다 먼저 등록 (아니면 "search" 를 id 로 읽으려다 422)

## 문제4) 회원 목록 (비밀번호 숨기기)
- models/users.py 에 `UserOut` (id, email) 모델
- `GET /user/` : `SELECT id, email FROM users` → `list[UserOut]` (ORM 버전은 전부 읽고 응답 모델이 걸렀지만, SQL 은 처음부터 필요한 컬럼만)

## 문제5) 이벤트 수 통계
`GET /user/stats` : 회원별 이벤트 수 `[{"email": "a@b.com", "count": 2}, ...]`
- 이벤트가 없는 회원도 0 으로 나오게 `LEFT JOIN` + `GROUP BY` (문제1 의 3번 SQL)
- 응답 모델 `UserStat` (email, count)

## 확인
"http://127.0.0.1:8000/event/?location=Zoom&skip=0&limit=1"
"http://127.0.0.1:8000/event/search?keyword=Fast"
http://127.0.0.1:8000/user/
http://127.0.0.1:8000/user/stats
```

## 문제1) pgAdmin 에서 확인
/docs 에서 회원 2명, 이벤트 4개(`creator_id` 를 넣어서 회원별 2개씩)를 만든 뒤 pgAdmin Query Tool 로 확인하세요.
1. users, event 테이블 전체 조회
2. 이벤트 제목과 만든 사람 이메일을 함께 조회 (JOIN)
3. 회원별 이벤트 수 (GROUP BY)
4. tags 에 python 이 들어있는 이벤트

select * from event;
select * from users;

select B.title, A.email
from users A, event B
where B.creator_id = A.id;

select creator_id, count(*)
from event
group by creator_id;

select A.email email, count(*) count
from users A LEFT OUTER JOIN event B
ON A.id= B.creator_id
group by A.email
order by A.email;

select
tags, tags::text,
tags::json,  --> json 포멧 그대로
tags::jsonb  --> jsonb  binary -> 조회 검색 빨라지는 효과
from event
where tags::jsonb ? 'python';
--where tags::text LIKE '%python%'; 문자열로 취급하며 해당 문구가 포함된 단어 모두 찾아버림(old-python이어도 포함됨)
