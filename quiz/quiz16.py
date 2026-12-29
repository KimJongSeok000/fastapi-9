
'''
[FastAPI 퀴즈16 - SQL 직접 작성 버전]

준비 : PostgreSQL 연습용 DB practice
실행 : python quiz/quiz16.py

문제1)
상품 테이블 product 를 CREATE TABLE 로 만드세요. (실행할 때마다 지우고 새로 만들기)
- id : 자동 번호 기본키 (SERIAL)
- name : 문자열, 필수
- category : 문자열, 필수
- price : 정수, 필수, 0 이상 (CHECK)
- stock : 정수, 기본값 0
조회 결과를 담을 pydantic 모델 Product 도 만드세요.

문제2)
아래 상품 5개를 INSERT 문 하나와 값 리스트로 한 번에 저장하세요.
키보드/전자/35000/10, 마우스/전자/18000/0, 노트/문구/2000/100, 볼펜/문구/1000/250, 모니터/전자/210000/3

문제3)
다음을 SQL 로 조회해서 출력하세요. (값은 모두 :이름 바인딩으로)
(1) 전체 상품 이름 목록
(2) 전자 카테고리 상품 중 가격이 20000원 이하인 상품
(3) 재고가 0 인 상품 (품절)
(4) 가격이 비싼 순서로 2개
(5) 카테고리별 상품 수와 평균 가격 (GROUP BY, 평균은 반올림한 정수)

문제4)
함수 change_price(product_id, rate) 를 만드세요.
가격을 rate 비율만큼 올립니다. (rate=0.1 → 10% 인상, 정수로 저장)
UPDATE ... RETURNING 으로 바뀐 상품을 받아서 출력하고, 없는 id 면 '상품이 없습니다' 를 출력하세요.

문제5)
재고가 0 인 상품을 DELETE 문 하나로 모두 삭제하고, 지운 행 수와 남은 상품 수를 출력하세요.
'''

from pydantic import BaseModel, Field, ValidationError
from sqlmodel import Session, create_engine, text
from sqlalchemy import bindparam

DATABASE_URL = "postgresql+psycopg://postgres:1234@localhost:5432/practice"

# 1. DB 연결 엔진 생상
engine = create_engine(DATABASE_URL, echo=True)     # DB 연동

# 문제1)
# 상품 테이블 product 를 CREATE TABLE 로 만드세요. (실행할 때마다 지우고 새로 만들기)
# - id : 자동 번호 기본키 (SERIAL)
# - name : 문자열, 필수
# - category : 문자열, 필수
# - price : 정수, 필수, 0 이상 (CHECK)
# - stock : 정수, 기본값 0
# 조회 결과를 담을 pydantic 모델 Product 도 만드세요.

class Product(BaseModel):
    id: int    
    name: str
    category: str
    price: int = Field(ge=0)
    stock: int = 0

def setup():
    with Session(engine) as session:
        session.exec(text("DROP TABLE IF EXISTS product"))
        session.exec(text("""
            CREATE TABLE product (
                id         SERIAL PRIMARY KEY,
                name       VARCHAR NOT NULL,
                category   VARCHAR NOT NULL,
                price      INTEGER NOT NULL CHECK (price >= 0),
                stock      INTEGER NOT NULL DEFAULT 0
            )
        """))
        session.commit()

# 문제2)
# 아래 상품 5개를 INSERT 문 하나와 값 리스트로 한 번에 저장하세요.
# 키보드/전자/35000/10, 마우스/전자/18000/0, 노트/문구/2000/100, 볼펜/문구/1000/250, 모니터/전자/210000/3
def create_data():
    with Session(engine) as session:
        session.exec(
            text("INSERT INTO product (name, category, price, stock) VALUES (:name, :category, :price, :stock)"),
            params=[
                {"name": "키보드", "category": "전자", "price": 35000, "stock": 10},
                {"name": "마우스", "category": "전자", "price": 18000, "stock": 0},
                {"name": "노트", "category": "문구", "price": 2000, "stock": 100},
                {"name": "볼펜", "category": "문구", "price": 1000, "stock": 250},
                {"name": "모니터", "category": "전자", "price": 210000, "stock": 3},
            ],
            )

        session.commit()

# 문제3)
# 다음을 SQL 로 조회해서 출력하세요. (값은 모두 :이름 바인딩으로)
# (1) 전체 상품 이름 목록
# (2) 전자 카테고리 상품 중 가격이 20000원 이하인 상품
# (3) 재고가 0 인 상품 (품절)
# (4) 가격이 비싼 순서로 2개
# (5) 카테고리별 상품 수와 평균 가격 (GROUP BY, 평균은 반올림한 정수)

def read():
    with Session(engine) as session:
        # (1) 전체 상품 이름 목록
        rows = session.exec(text("SELECT name FROM product")).scalars().all()     #mappings().all()도 가능
        # products = [row["name"] for row in rows]
        print(rows)

        # (2) 전자 카테고리 상품 중 가격이 20000원 이하인 상품
        # rows = session.exec(text("SELECT name FROM product WHERE category = '전자' AND price <= 20000 ")).scalars().all()
        rows = session.exec(text("SELECT name FROM product WHERE price <= :max_price AND category = :category"),
                                params={"max_price":20000, "category":"전자"}).scalars().all()
        # products = [Product.model_validate(row) for row in rows]
        print(rows)

        # (3) 재고가 0 인 상품 (품절)
        rows = session.exec(text("SELECT name FROM product WHERE stock = :stock"),
                                params={"stock":0}).scalars().all()
        # products = [Product.model_validate(row) for row in rows]
        print(rows)

        # (4) 가격이 비싼 순서로 2개
        rows = session.exec(text("SELECT name, price FROM product ORDER BY price desc LIMIT :limit"),
                                params={"limit":2}).mappings().all()
        # products = [Product.model_validate(row) for row in rows]
        print(rows)

        # (5) 카테고리별 상품 수와 평균 가격 (GROUP BY, 평균은 반올림한 정수)
        rows = session.exec(text("""SELECT category, COUNT(*) prd_count, ROUND(AVG(price))::INTEGER prd_avg
                                FROM product GROUP BY category """)).mappings().all()
        # for row in rows:
        print(rows)


# 문제4)
# 함수 change_price(product_id, rate) 를 만드세요.
# 가격을 rate 비율만큼 올립니다. (rate=0.1 → 10% 인상, 정수로 저장)
# UPDATE ... RETURNING 으로 바뀐 상품을 받아서 출력하고, 없는 id 면 '상품이 없습니다' 를 출력하세요.

def change_price(product_id: int, rate: float):
    with Session(engine) as session:
        row = session.exec(text("""
                                UPDATE product
                                SET price = FLOOR (price * ( 1 + :rate))
                                WHERE id = :product_id
                                RETURNING id, name, category, price, stock
                                """),
                            params={"rate":rate, "product_id":product_id}).mappings().first()
        session.commit()
        product = Product.model_validate(row) if row else None
        # if row is None:
        #     print("상품이 없습니다")
        #     return None
        print(product)

def update():
    change_price(3, 0.2)
    change_price(2, 0.5)

# 문제5)
# 재고가 0 인 상품을 DELETE 문 하나로 모두 삭제하고, 지운 행 수와 남은 상품 수를 출력하세요.

def delete():
    with Session(engine) as session:
        rowcount_deleted = session.exec(text("DELETE FROM product WHERE stock = 0")).rowcount
        session.commit()
        print("지운 행 수 :", rowcount_deleted)
        count = session.exec(text("SELECT COUNT(*) FROM product")).scalar_one()
        print("남은 데이터 수 :", count)


if __name__ == "__main__":
    setup()
    create_data()
    read()
    update()
    delete()