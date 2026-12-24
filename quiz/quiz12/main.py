'''
[FastAPI 퀴즈12 - Jinja]

실행 : cd quiz/quiz12  →  uvicorn main:app --reload

영화 목록 사이트를 만듭니다. movies 리스트를 사용하세요.

문제1) templates/base.html
  공통 레이아웃을 만드세요. 제목(title) block, 본문(content) block,
  상단 메뉴(전체 / 액션 / 드라마 링크 → /?genre=액션 ...) 포함

문제2) templates/macros.html
  movie_card(movie) 매크로 : 제목, 장르, 평점을 보여주고
  평점이 9.0 이상이면 "추천" 표시, 개봉 연도가 2020 이후면 "최신" 표시

문제3) templates/index.html (GET /)
  - base.html 상속, movie_card 매크로로 영화 목록 출력
  - 쿼리 매개변수 genre 가 있으면 그 장르만 (서버에서 거르기), 제목에 "액션 영화" 처럼 장르 표시
  - 영화가 없으면 "영화가 없습니다" (for ~ else)
  - 맨 아래 평균 평점 (소수점 1자리)

문제4) templates/detail.html (GET /movies/{movie_id})
  - 제목은 upper 필터, 출연 배우는 join 필터로 ", " 연결
  - 줄거리는 30글자까지만 (truncate)
  - 없는 영화면 404 (HTTPException)
'''
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Request, status   # HTTPException : 문제4 에서 사용
from fastapi.templating import Jinja2Templates

app = FastAPI()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

movies = [
    {"id": 1, "title": "Inception", "genre": "액션", "rating": 9.2, "year": 2010,
     "actors": ["디카프리오", "조셉 고든 레빗"], "story": "꿈속의 꿈으로 들어가 생각을 훔치는 특수 요원들의 이야기"},
    {"id": 2, "title": "Top Gun Maverick", "genre": "액션", "rating": 9.0, "year": 2022,
     "actors": ["톰 크루즈", "마일즈 텔러"], "story": "전설적인 파일럿 매버릭이 후배들을 가르치며 불가능한 임무에 도전한다"},
    {"id": 3, "title": "About Time", "genre": "드라마", "rating": 8.8, "year": 2013,
     "actors": ["도널 글리슨", "레이첼 맥아담스"], "story": "시간을 되돌리는 능력을 가진 남자가 진짜 행복의 의미를 깨닫는 이야기"},
    {"id": 4, "title": "The Whale", "genre": "드라마", "rating": 8.5, "year": 2022,
     "actors": ["브렌든 프레이저"], "story": "세상과 단절된 채 살아가던 남자가 딸과의 관계를 회복하려 한다"},
]


# 문제3 : GET /
#   쿼리 매개변수 genre 가 있으면 그 장르의 영화만 걸러서 index.html 에 넘기세요
#   템플릿에 넘길 값 : movies(거른 목록), genre
@app.get("/")
async def index(request: Request, genre: Optional[str] = None):
    # TODO
  if genre is None:
    return templates.TemplateResponse(request, "index.html", {"movies":movies, "genre":genre})
  # 해당 장르만 걸러내기
  result = [movie for movie in movies if movie["genre"] == genre]
  return templates.TemplateResponse(request, "index.html", {"movies":result, "genre":genre})


# 문제4 : GET /movies/{movie_id}
#   movie_id 와 같은 영화를 찾아 detail.html 에 넘기세요 (넘길 값 : movie)
#   없으면 404 (HTTPException, detail="영화가 없습니다")
@app.get("/movies/{movie_id}")
async def detail(request: Request, movie_id: int):
    # TODO
  for movie in movies:
    if movie["id"] == movie_id:
      return templates.TemplateResponse(request, "detail.html", {"movie":movie})
  raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="영화가 없습니다")
