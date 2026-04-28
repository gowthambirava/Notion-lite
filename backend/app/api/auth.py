from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import User
from app.schemas import UserCreate, Login, Token, UserOut
from app.core.security import hash_password, verify_password, create_token
from app.api.deps import get_current_user
router=APIRouter(prefix='/auth', tags=['Auth'])
@router.post('/register', response_model=Token)
def register(data:UserCreate, db:Session=Depends(get_db)):
    if db.query(User).filter(User.email==data.email).first(): raise HTTPException(400,'Email already registered')
    user=User(name=data.name,email=data.email,hashed_password=hash_password(data.password)); db.add(user); db.commit(); db.refresh(user)
    return {'access_token':create_token({'sub':str(user.id)}),'user':user}
@router.post('/login', response_model=Token)
def login(data:Login, db:Session=Depends(get_db)):
    user=db.query(User).filter(User.email==data.email).first()
    if not user or not verify_password(data.password,user.hashed_password): raise HTTPException(401,'Invalid email or password')
    return {'access_token':create_token({'sub':str(user.id)}),'user':user}
@router.get('/me', response_model=UserOut)
def me(user=Depends(get_current_user)): return user
