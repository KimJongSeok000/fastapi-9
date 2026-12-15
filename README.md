FastAPI


실행

1. 가상환경 만들기 (fastapi-9 폴더에서)
python -m venv .venv

2. 가상환경 실행(켜기)
.venv/Scripts/activate
.venv\Scripts\activate

-mac/linux
source .venv/bin/activate

3. 패키지 설치(라이브러리 기술 다운로드 설치) : 가상환경 안에서 설치
pip install 설치할 패키지

4. 설치 목록을 활용해서 설치
    1) 보유한 설치 목록을 파일로 저장
        pip freeze > requirements.txt
    2) 설치 목록을 기반으로 설치
        pip install -r requirements.txt

5. 가상환경 끄기
    deactivate

6. VS Code 인터프리터 선택
    Ctrl + Shift + P -> Python : Select Interpreter -> .venv