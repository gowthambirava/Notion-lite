from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db.session import get_db
from app.models import Note, Task, Comment
from app.schemas import CommentCreate
from app.api.deps import get_current_user, require_role
router=APIRouter(tags=['Bonus'])
@router.get('/workspaces/{workspace_id}/search')
def search(workspace_id:int,q:str,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    notes=db.query(Note).filter(Note.workspace_id==workspace_id,or_(Note.title.contains(q),Note.content.contains(q))).all()
    tasks=db.query(Task).filter(Task.workspace_id==workspace_id,or_(Task.title.contains(q),Task.description.contains(q))).all()
    return {'notes':[{'id':n.id,'title':n.title} for n in notes], 'tasks':[{'id':t.id,'title':t.title,'status':t.status} for t in tasks]}
@router.post('/comments')
def comment(data:CommentCreate,db:Session=Depends(get_db),user=Depends(get_current_user)):
    c=Comment(target_type=data.target_type,target_id=data.target_id,body=data.body,user_id=user.id); db.add(c); db.commit(); db.refresh(c); return c
