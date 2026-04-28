from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta
import os
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
SECRET_KEY=os.getenv('SECRET_KEY','change-this-secret-key'); ALGORITHM='HS256'
def hash_password(p): return pwd_context.hash(p)
def verify_password(p,h): return pwd_context.verify(p,h)
def create_token(data, minutes=1440):
    payload=data.copy(); payload['exp']=datetime.utcnow()+timedelta(minutes=minutes)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
def decode_token(token):
    try: return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError: return None
