# 세션 로그인 (Jinja 화면 + SessionMiddleware)


## 1. 화면(Jinja) 서비스에는 세션

| | JWT (planner-final, planner-text) | 세션 (planner-session) |
|---|---|---|
| 누가 쓰나 | React, 앱, 다른 서버 같은 **API 클라이언트** | **브라우저가 서버의 HTML 화면을 직접** 보는 서비스 |
| 로그인 결과 | 토큰 문자열을 응답 → 클라이언트가 저장 | 서버가 `Set-Cookie` 로 세션 쿠키를 내려준다 |
| 다음 요청 | 클라이언트가 `Authorization: Bearer 토큰` 헤더를 **직접 붙인다** | 브라우저가 쿠키를 **자동으로** 붙인다 |
| `<a href>`, `<form>` | 헤더를 붙일 수 없다 → JavaScript 가 필요 | 그대로 동작 |
| 로그아웃 | 토큰을 지워도 만료 전까지는 유효 | 세션을 비우면 바로 끝 |
| 스프링 과정 | JwtProvider | HttpSession, LoginManager |

Jinja 화면에서는 링크 클릭, form 제출이 전부 브라우저가 보내는 요청이라 **쿠키가 자동으로 붙는 세션**이 자연스럽다.

## 2. FastAPI 의 세션 : SessionMiddleware

```python
from starlette.middleware.sessions import SessionMiddleware
app.add_middleware(SessionMiddleware, secret_key=settings.SESSION_SECRET_KEY)
```

- 등록하면 라우트에서 `request.session` (딕셔너리) 를 쓸 수 있다
  - 로그인 : `request.session["user_id"] = user.id`
  - 확인   : `request.session.get("user_id")` (없으면 None = 로그인 안 함)
  - 로그아웃 : `request.session.clear()`
- 값은 서버가 아니라 **서명된 쿠키** (이름 `session`) 에 담겨 브라우저에 있다
  - 서버 비밀키로 서명(itsdangerous) → 브라우저에서 값을 바꾸면 서명이 맞지 않아 무시된다
  - 암호화는 아니다 (base64 로 내용이 보인다) → **비밀번호 같은 비밀 값은 넣지 않는다**. 사용자 번호·이메일 정도만
  - 스프링 HttpSession 은 서버 메모리에 저장 → 방식은 다르지만 쓰는 법(꺼내고 넣고 비우고)은 같다
- 비밀키는 `.env` 의 `SESSION_SECRET_KEY` (코드·git 에 올리지 않는다)

## 3. 로그인한 사용자 확인 (의존성)

```python
# auth/session.py
def get_login_user(request: Request, session: SessionDep) -> User | None:   # 로그인 안 했으면 None
    user_id = request.session.get("user_id")
    return user_queries.get_user(session, user_id) if user_id else None    # SELECT ... FROM users WHERE id = :id

def login_required(request: Request, user: LoginUser) -> User:              # 로그인 안 했으면 로그인 화면으로
    if user is None:
        raise LoginRequired(request.url.path)                               # main.py 가 /login?next=... 로 보낸다
    return user
```

- 화면 라우트 : 로그인이 필요하면 `user: RequiredUser` 만 매개변수에 적는다 (JWT 버전의 `Depends(authenticate)` 자리)
- API 는 401 을 응답했지만, 화면은 **로그인 화면으로 이동(redirect)** 시키는 것이 자연스럽다

## 4. 본인 글만 수정·삭제

```
수정 화면 GET /events/3/edit   ─┐
수정 저장 POST /events/3/edit  ─┼─→ get_own_event(3, user) : 없으면 404, 작성자가 아니면 403
삭제      POST /events/3/delete ┘
```

- 화면에서 **수정·삭제 버튼을 작성자에게만** 보여주는 것은 편의일 뿐, 주소를 직접 입력하면 요청이 간다
  → **서버에서 반드시 다시 확인**한다 (`event.creator_id != user.id` 이면 403)
- 삭제는 링크(GET)가 아니라 form(POST) 으로 : 링크는 검색 엔진·미리보기가 눌러 버릴 수 있다

## 5. form 처리 흐름 (PRG : Post → Redirect → Get)

```
POST /events/new  →  저장 성공  →  303 Redirect /events/5  →  GET /events/5 (상세 화면)
                  →  입력 오류  →  같은 form 화면을 오류 메시지와 함께 다시 보여준다 (저장 안 함)
```

- 저장한 뒤 화면을 바로 그리지 않고 redirect → 새로고침해도 다시 저장되지 않는다
- 303 See Other : "POST 결과는 GET 으로 보러 가라"
- 한 번만 보여줄 안내 문구(플래시 메시지)는 세션에 넣었다가 다음 화면에서 꺼내 지운다

## 6. JWT 를 쿠키에 담기 (planner-cookie)

세션 대신 **planner-final 과 같은 JWT** 를 쓰되, 헤더가 아니라 **쿠키**로 주고받는 방법입니다. 화면·SQL·작성자 확인은 planner-session 과 같습니다.

```python
# 로그인 : redirect 응답에 토큰 쿠키를 붙인다
response = RedirectResponse(next_url, status_code=303)
response.set_cookie("access_token", create_access_token(user.email),
                    max_age=3600, httponly=True, samesite="lax", secure=settings.COOKIE_SECURE)

# 로그인 확인 : 쿠키에서 토큰을 꺼내 서명·만료 확인 → 이메일 → users 테이블
token = request.cookies.get("access_token")
email = verify_access_token(token)["user"]           # 위조·만료면 실패 → 로그인 안 한 것으로

# 로그아웃
response.delete_cookie("access_token")
```

| | 세션 (planner-session) | JWT 쿠키 (planner-cookie) |
|---|---|---|
| 쿠키에 담는 것 | user_id (SessionMiddleware 가 서명) | JWT (이메일 + 만료, 우리가 서명) |
| 만료 | 쿠키 max_age | 토큰 exp (쿠키 max_age 도 같게) |
| 로그아웃 | 세션 비우기 | 쿠키 삭제 (토큰은 exp 까지 유효) |
| 같은 토큰을 API 에도 | 안 됨 | 됨 : API 는 헤더, 화면은 쿠키로 같은 토큰을 받을 수 있다 |
| 자바스크립트로 읽기 | 못 함 (HttpOnly) | 못 함 (httponly=True) |

- **HttpOnly** : localStorage(React 예제)와 달리 자바스크립트로 토큰을 읽을 수 없다 → XSS 로 토큰을 훔쳐 가지 못한다
- **SameSite=lax** : 다른 사이트의 form 이 우리 서버로 POST 를 보내도 쿠키가 붙지 않는다 → CSRF 방지
- 쿠키는 **응답 객체에** 붙이는 것 → redirect 응답을 먼저 만들고 `set_cookie` / `delete_cookie` 를 부른 뒤 돌려준다
