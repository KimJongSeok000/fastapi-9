# quiz18.md

# FastAPI 퀴즈18

퀴즈 18. 현재 planner 에 그대로 적용 (마지막 커밋 : 로그인사용자 의존성처리, 예외발생 대응처리)

실행 : `cd planner` → `uvicorn main:app --reload`
준비 : 회원가입 화면(`/user/signup`)에서 계정 2개를 만들어 두세요. (예 : a@a.com, b@b.com)

문제1 은 코드를 고치지 않고 답만 적는 문제, 문제2 ~ 5 는 코드를 추가하는 문제입니다.
문제2 → 5 순서대로 풀면 앞 문제에서 만든 것을 다음 문제에서 사용합니다.

---

## 문제1) 흐름 이해하기 (코드 작성 없음)

**1-1.** 로그인하지 않은 상태로 브라우저에서 `/user/mypage` 에 들어갔습니다. 아래 일이 일어나는 순서대로 번호를 적으세요.

```
( ) login_required() 가 user 가 None 인 것을 보고 LoginRequiredError 를 발생시킨다
( ) get_session() 이 DB 세션을 만든다
( ) 브라우저가 /user/login 을 다시 요청해서 로그인 화면이 보인다
( ) get_login_user() 가 request.session 에서 user_id 를 찾는다 → 없어서 None
( ) main.py 에 등록한 예외 처리기가 RedirectResponse("/user/login", 303) 를 응답한다
( ) mypage() 함수는 실행되지 않는다
```

**1-2.** `auth/session.py` 의 두 타입 별명을 보고 빈칸을 채우세요.

```python
LoginUserDep = Annotated[User | None, Depends(get_login_user)]
RequiredUserDep = Annotated[User, Depends(login_required)]
```

| | 로그인 안 했을 때 함수에 들어오는 값 | 이런 화면에 사용 |
|---|---|---|
| `LoginUserDep` | ( ) | 로그인 안 해도 볼 수 있지만, 로그인했으면 내 정보를 보여주는 화면 |
| `RequiredUserDep` | 함수가 실행되지 않음 → ( ) 화면으로 이동 | ( ) 화면 |

**1-3.** 아래 질문에 한두 줄로 답하세요.

1. `request.session["user_id"] = user.id` 로 저장한 값은 어디에 저장되나요? (서버 메모리 / 브라우저 쿠키 / DB 중)
2. 세션에 비밀번호를 저장하면 안 되는 이유는?
3. `login_user()` 에서 값을 넣기 전에 `request.session.clear()` 를 먼저 하는 이유는?
4. `base.html` 에서 `{% if request.session.get("user_id") %}` 를 쓸 수 있는 이유는? (힌트 : `TemplateResponse(request, ...)`)
5. `main.py` 의 `SessionMiddleware` 줄을 지우면 어떻게 될까요?

---

## 문제2) 로그인 후 원래 보려던 화면으로 돌아가기

지금은 로그인이 필요한 화면에 들어가면 로그인 화면으로 가고, 로그인하면 항상 마이페이지로 갑니다.
**원래 들어가려던 화면으로 돌아가게** 바꾸세요.

```
/user/mypage 접속 (로그인 안 함)
→ /user/login?next=/user/mypage ← 돌아갈 주소를 next 에 담아서 이동
→ 로그인 성공
→ /user/mypage 로 이동 ← next 주소로
```

1. `main.py` 의 예외 처리기 : `/user/login` 대신 `/user/login?next=원래주소` 로 이동
- 원래 주소는 예외 객체에 들어 있습니다 (`LoginRequiredError(request.url.path)` → `ex.url`)
- 주소는 `from urllib.parse import quote` 의 `quote(ex.url)` 로 감싸서 넣기
2. `GET /user/login` : 쿼리 매개변수 `next` 를 받아서 (기본값 `"/user/mypage"`) 템플릿에 넘기기
3. `login.html` : form 안에 `<input type="hidden" name="next" value="{{ next }}">` 추가
4. `POST /user/login` : form 에서 `next` 를 받아서 (`Annotated[str, Form()] = "/user/mypage"`) 로그인 성공하면 그 주소로 이동
- 로그인 실패로 화면을 다시 보여줄 때도 `next` 를 다시 넘겨주기
5. (보안) `next` 가 `/` 로 시작하지 않거나 `//` 로 시작하면 `/user/mypage` 로 바꾸기
- 이유를 주석으로 적어 보세요. (힌트 : `/user/login?next=https://나쁜사이트.com`)

확인 : 로그아웃 → 주소창에 `/user/mypage` 입력 → 로그인 화면 주소에 `?next=/user/mypage` 가 붙는지 → 로그인하면 마이페이지로

---

## 문제3) 로그인한 사용자만 이벤트 등록 (작성자 자동 저장)

지금의 `POST /event/new` 는 JSON 으로 받고, `creator_id` 를 직접 입력해야 합니다.
**화면(form)으로 등록하고, 작성자는 로그인한 사용자로 자동 저장**되게 만드세요.

1. `GET /event/create` : `templates/events/create.html` 화면 (로그인한 사용자만 → `RequiredUserDep`)
- 입력 칸 : 제목(title), 이미지 주소(image), 설명(description), 태그(tags), 장소(location)
- 태그는 한 칸에 `python, fastapi` 처럼 쉼표로 입력
2. `POST /event/create` : form 값 받기 → `EventCreate` 만들기 → `event_repository.create_event()` → `/user/mypage` 로 이동(303)
- 태그 문자열 → 리스트 : `[t.strip() for t in tags.split(",") if t.strip()]`
- `creator_id` 는 form 에서 받지 않고 **`user.id`** (로그인한 사용자)
3. `mypage.html` 에 `이벤트 등록` 링크 추가
4. 라우트 위치 : `/create` 는 `/{id}` 보다 **위에** (퀴즈17 의 `/search` 와 같은 이유)

확인 : 로그아웃 상태로 `/event/create` → 로그인 화면 → 로그인하면 등록 화면으로 돌아오는지 (문제2) → 등록하면 마이페이지에 보이는지

---

## 문제4) 예외 클래스와 처리기를 errors 폴더로 정리하기

지금 `LoginRequiredError` 는 `auth/session.py` 에, 처리기는 `main.py` 에 있습니다.
`errors/` 폴더(지금은 연습용 코드만 있음)로 옮겨서 정리하세요.

1. `errors/exceptions.py` : `LoginRequiredError` 클래스를 옮기기 (연습용 CustomError 들은 지우기)
2. `auth/session.py` : 클래스를 지우고 `from errors.exceptions import LoginRequiredError` 로 가져오기
3. `errors/handlers.py` : 처리기 함수(문제2 에서 고친 것)를 옮기고, 등록 함수 만들기
```python
def register_exception_handlers(app: FastAPI):
app.add_exception_handler(LoginRequiredError, 처리기함수)
```
4. `main.py` : `@app.exception_handler` 부분을 지우고 `register_exception_handlers(app)` 한 줄로
5. `errors/__init__.py` 가 없으면 만들기 (빈 파일)

생각해 보기 : `errors/exceptions.py` 에서 `main.py` 나 `routes` 를 import 하면 안 되는 이유는?

확인 : 문제2 의 동작이 그대로인지

---

## 문제5) 내가 만든 이벤트만 삭제하기

마이페이지의 이벤트 옆에 삭제 버튼을 만들고, **내가 만든 이벤트만** 지울 수 있게 하세요.

1. `errors/exceptions.py` 에 `NotOwnerError` 추가 (지우려던 이벤트 id 를 `self.event_id` 에 저장)
2. `POST /event/{id}/remove` (form 은 DELETE 를 보낼 수 없어서 POST)
- `RequiredUserDep` 로 로그인한 사용자 받기
- 이벤트가 없으면 → `HTTPException(404)`
- `event.creator_id != user.id` 이면 → `raise NotOwnerError(id)`
- 내 이벤트면 → `event_repository.delete_event()` → `/user/mypage` 로 이동(303)
3. `errors/handlers.py` : `NotOwnerError` 처리기 → `templates/error.html` 화면을 **403** 으로 응답
- 화면에 "N번 이벤트는 내가 만든 이벤트가 아닙니다" + 마이페이지 링크
- `register_exception_handlers` 에 등록하기
4. `mypage.html` : 이벤트마다 삭제 버튼 (`<form method="post" action="/event/{{ event.id }}/remove">`)

확인 (계정 2개 필요)
- a 계정으로 이벤트 등록, b 계정으로 이벤트 등록
- a 로 로그인해서 내 이벤트 삭제 → 마이페이지에서 사라지는지
- a 로 로그인한 상태에서 b 의 이벤트 번호로 직접 요청 → 403 오류 화면이 나오는지
(힌트 : `/docs` 에서 `POST /event/{id}/remove` 를 실행해도 브라우저 세션 쿠키가 같이 전달됩니다)