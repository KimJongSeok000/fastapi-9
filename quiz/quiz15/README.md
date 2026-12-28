# FastAPI 퀴즈15 - planner 기능 추가

퀴즈14 결과를 복사한 상태입니다. 아래 기능을 추가하세요.

실행 : `cd quiz/quiz15` → `uvicorn main:app --reload`

## 문제1) 태그 검색
`GET /event/search?tag=python` : tags 에 python 이 들어있는 이벤트 목록
(※ `/event/{id}` 보다 먼저 등록)

## 문제2) 목록 필터
`GET /event/?location=Google Meet&limit=2` : location(생략 가능)이 같은 이벤트만, 최대 limit 개 (기본 10, 1~100)

## 문제3) 회원 응답에서 비밀번호 숨기기
- models/users.py 에 `UserOut` (email, events) 모델 추가
- `GET /user/` : 전체 회원 목록을 `list[UserOut]` 으로 응답 → password 가 나오지 않는지 확인

## 문제4) 내가 만든 이벤트
- `POST /event/new?email=회원이메일` : 이벤트를 만들면서 그 회원의 events 에도 추가하세요
- 없는 회원이면 404
- routes/users.py 의 `users` 딕셔너리를 import 해서 사용 (`from routes.users import users`)
- `GET /user/{email}/events` : 그 회원이 만든 이벤트 목록 (없는 회원 404)