
# 패스워드 헤싱
# 암호화

# 평문 <-> 암호문

# 암호화 : 평문 -> 암호문
# 복호화 : 암호문 -> 평문

from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

pwd_context = PasswordHash((BcryptHasher(),))


class HashPassword:
    def create_hash(self, password: str) -> str:
        # "1234" → "$2b$12$...." (실행할 때마다 다른 값 : salt)
        return pwd_context.hash(password)

    def verify_hash(self, plain_password: str, hashed_password: str) -> bool:
        # 입력한 비밀번호를 같은 방식으로 해싱해서 저장된 해시와 비교
        return pwd_context.verify(plain_password, hashed_password)