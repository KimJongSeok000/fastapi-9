

# FastAPI 퀴즈10 - 도서 관리 API 개선 (응답 모델 + 오류 처리)

퀴즈7 의 도서 관리 API(quiz/quiz07)를 복사해서 개선하세요.

실행 : `cd quiz/quiz10` → `uvicorn api:app --reload`

## 문제1) 상태 코드
- 도서 추가 성공 : 201
- 같은 id 추가 : 409 (`HTTPException`)
- 없는 id 조회/수정/삭제 : 404
- 삭제 성공 : 204 (바디 없음)

## 문제2) 응답 모델 (model.py)
- `BookOut` : id, title, author, price (재고 stock 은 응답에서 숨기기)
- `BookList` : books (BookOut 리스트)
- 전체 조회, 검색 → `BookList`, 단건 조회 → `BookOut`
- `BookStats` : count, total_stock, avg_price → 통계 응답 모델

## 문제3) 재고 차감
- POST /books/{book_id}/order?quantity=2 : 재고를 quantity 만큼 줄이세요
- 재고가 부족하면 사용자 정의 예외 `OutOfStockError` → 예외 처리기에서 409 와
`{"error": "OUT_OF_STOCK", "title": 책제목, "stock": 남은재고}` 응답
- 성공하면 `{"message": "주문 완료", "stock": 남은재고}`

## 문제4)
없는 책을 찾는 코드가 여러 번 반복됩니다. `find_book(book_id) -> Book` 함수를 만들어서
없으면 그 함수 안에서 404 를 raise 하게 바꾸세요.