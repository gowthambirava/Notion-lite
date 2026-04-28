from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate, TaskOut
from app.api.deps import get_current_user, require_role
from app.websocket.manager import manager
router=APIRouter(prefix='/workspaces/{workspace_id}/tasks', tags=['Tasks'])
VALID=['todo','in_progress','done']
@router.post('', response_model=TaskOut)
async def create_task(workspace_id:int,data:TaskCreate,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    if data.status not in VALID: raise HTTPException(400,'Invalid status')
    task=Task(workspace_id=workspace_id,title=data.title,description=data.description,status=data.status,position=data.position,created_by=user.id); db.add(task); db.commit(); db.refresh(task)
    await manager.broadcast(workspace_id, {'type':'task_changed'}); return task
@router.get('', response_model=list[TaskOut])
def list_tasks(workspace_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    return db.query(Task).filter_by(workspace_id=workspace_id).order_by(Task.status,Task.position).all()
@router.put('/{task_id}', response_model=TaskOut)
async def update_task(workspace_id:int,task_id:int,data:TaskUpdate,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    task=db.query(Task).filter_by(id=task_id,workspace_id=workspace_id).first()
    if not task: raise HTTPException(404,'Task not found')
    for k,v in data.model_dump(exclude_unset=True).items():
        if k=='status' and v not in VALID: raise HTTPException(400,'Invalid status')
        setattr(task,k,v)
    db.commit(); db.refresh(task); await manager.broadcast(workspace_id, {'type':'task_changed'}); return task
@router.delete('/{task_id}')
async def delete_task(workspace_id:int,task_id:int,db:Session=Depends(get_db),user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    task=db.query(Task).filter_by(id=task_id,workspace_id=workspace_id).first()
    if not task: raise HTTPException(404,'Task not found')
    db.delete(task); db.commit(); await manager.broadcast(workspace_id, {'type':'task_changed'}); return {'message':'Deleted'}
