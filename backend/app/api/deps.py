from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import User, WorkspaceMember
from app.core.security import decode_token
oauth2_scheme=OAuth2PasswordBearer(tokenUrl='/api/auth/login')
def get_current_user(token:str=Depends(oauth2_scheme), db:Session=Depends(get_db)):
    payload=decode_token(token)
    if not payload: raise HTTPException(status_code=401, detail='Invalid or expired token')
    user=db.query(User).filter(User.id==int(payload.get('sub'))).first()
    if not user: raise HTTPException(status_code=401, detail='User not found')
    return user
def get_role(db, workspace_id, user_id):
    m=db.query(WorkspaceMember).filter_by(workspace_id=workspace_id,user_id=user_id).first()
    return m.role if m else None
def require_role(db, workspace_id, user_id, allowed):
    role=get_role(db, workspace_id, user_id)
    if role not in allowed: raise HTTPException(status_code=403, detail='Permission denied')
    return role
