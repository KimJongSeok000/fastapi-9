# FastAPI 퀴즈13 - todo 화면 개선

# todos 폴더를 참고해서 화면이 있는 todo 앱을 개선하세요.

# 실행 : `cd quiz/quiz13` → `uvicorn main:app --reload` → http://127.0.0.1:8000/todo

# ## 문제1) 번호 겹침 해결
# 삭제 기능이 생기면 `len(todo_list) + 1` 로 번호를 붙일 때 번호가 겹칩니다.
# **가장 큰 id + 1** 로 번호를 붙이세요.

# ## 문제2) 새로고침 중복 등록 막기 (PRG 패턴)
# 할 일을 추가한 뒤 새로고침(F5)을 누르면 같은 할 일이 또 추가됩니다.
# POST /todo 처리 후 화면을 바로 응답하지 말고 `RedirectResponse("/todo", status_code=303)` 로
# 목록 화면으로 **이동**시키세요. (Post → Redirect → Get)

# ## 문제3) 완료 체크
# - Todo 에 done(bool, 기본 False) 추가
# - 목록의 각 항목에 [완료] 버튼 : `POST /todo/{todo_id}/done` → done 반대로 바꾸고 목록으로 이동
# - 완료된 항목은 취소선(`text-decoration-line-through`)으로 표시

# ## 문제4) 삭제
# - 각 항목에 [삭제] 버튼 : `POST /todo/{todo_id}/delete` → 삭제 후 목록으로 이동
# - HTML form 은 GET, POST 만 보낼 수 있어서 DELETE 메서드 대신 POST + /delete 경로를 쓴다

# ## 문제5) 화면 정보
# - 목록 위에 `전체 3개 / 완료 1개 / 남은 일 2개` 표시 (템플릿에서 계산)
# - 쿼리 매개변수 `?filter=done` / `?filter=todo` 로 완료/미완료만 보기 링크
