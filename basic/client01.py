
# 서버 실행 -> /docs 경로에서 요청 or postman 툴에서 요청

# client 입장으로 외부에서 요청을 보내는 기능

# client 역할로 요청 -> 서버 todos

# 1) cd todos   uvicorn api:app --reload
# 2) 클라이언트 실행 fastapi-9  python basic/client01.py

# requests

import httpx
import requests

BASE_URL = 'http://127.0.0.1:8000' # 고정된 설정값 or 상수값(대문자 사용)

# 1. requests

# http://127.0.0.1:8000
#      POST                       json = dict -> JSON 바디 전달
res = requests.post(f'{BASE_URL}/todo', json={'id':1, 'item':'requests 추가'})
print("POST :", res.status_code, res.json())

res = requests.post(f'{BASE_URL}/todo', json={'id':2, 'item':'두번째 추가요청'})
print("POST :", res.status_code, res.json())

# GET : 조회요청 -> 응답 JSON -> res.json() 변환
res = requests.get(f'{BASE_URL}/todo')
print("GET :", res.status_code, res.json())
for todo in res.json()['todos']:
    # print(todo)
    print(todo['id'], todo['item'])

# GET 쿼리 매개변수     params
#                http://127.0.0.1:8000/todo?detail=true
res = requests.get(f'{BASE_URL}/todo/1', params={'detail':True})
# requests.get(f'{BASE_URL}/todo/1', params={'skip':5, 'limit':10})
#                http://127.0.0.1:8000/todo?skip=5&limit=10
print("GET :", res.url, res.json())

# PUT 업데이트
res = requests.put(f'{BASE_URL}/todo/1', json={'item':'requests put 수정'})
print('PUT :', res.status_code, res.json())

# 실패
res = requests.post(f'{BASE_URL}/todo', json={"id":"abc"})
print("POST :", res.status_code, res.json())
print(res.json()['detail'][0]['type'])
print(res.json()['detail'][0]['msg'])

# DELETE
res = requests.delete(f'{BASE_URL}/todo/2')
print("DELETE :", res.status_code, res.json())

# 2. httpx  요청을 수행하는 기능 requests와 비슷. 비동기(async) 지원

res = httpx.get(f'{BASE_URL}/todo')
print("httpx GET :", res.status_code, res.json())

# 동일한 주소로 여러번 요청     httpx base_url
with httpx.Client(base_url=BASE_URL) as client:
    client.post('/todo', json={'id':3, 'item':'httpx 추가'})
    res = client.get("/todo/3")
    print(res.json())
    client.delete("/todo/3")
    res = client.get("/todo/3")
    print(res.json())


