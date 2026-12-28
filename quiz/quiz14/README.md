# FastAPI 퀴즈14 - 이벤트 변경 라우트 추가

planner 폴더를 복사한 상태입니다. 이벤트 수정 기능을 추가하세요.

실행 : `cd quiz/quiz14` → `uvicorn main:app --reload`

## 문제1) models/events.py
수정할 때 받을 모델 `EventUpdate` 를 만드세요.
- title, image, description, tags, location 모두 **생략 가능** (Optional, 기본값 None)
- 바꾸고 싶은 값만 보내면 그 값만 바뀌게 할 것

## 문제2) routes/events.py
`PUT /event/{id}` 를 만드세요.
- 바디 : EventUpdate
- 보낸 값만 바꾸기 : `body.model_dump(exclude_unset=True)` 로 보낸 값만 dict 로 꺼내서 반복문으로 `setattr(event, 키, 값)`
- 응답 : 수정된 Event
- 없는 id 면 404

## 문제3)
`POST /event/new` 에서 같은 id 의 이벤트가 이미 있으면 409 로 응답하세요.

## 확인
1. POST /event/new 로 이벤트 추가
2. PUT /event/1 에 `{"title": "제목만 수정"}` → 제목만 바뀌고 나머지는 그대로인지 확인