from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Note, NoteVersion
from app.schemas import NoteCreate, NoteUpdate, NoteOut
from app.api.deps import get_current_user, require_role
from app.websocket.manager import manager
router=APIRouter(prefix='/workspaces/{workspace_id}/notes', tags=['Notes'])
@router.post('', response_model=NoteOut)
async def create_note(workspace_id:int, data:NoteCreate, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    note=Note(workspace_id=workspace_id,title=data.title,content=data.content,updated_by=user.id); db.add(note); db.commit(); db.refresh(note)
    await manager.broadcast(workspace_id, {'type':'note_created','note':{'id':note.id,'title':note.title,'content':note.content}}); return note
@router.get('', response_model=list[NoteOut])
def list_notes(workspace_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    return db.query(Note).filter_by(workspace_id=workspace_id).order_by(Note.updated_at.desc()).all()
@router.get('/{note_id}', response_model=NoteOut)
def get_note(workspace_id:int,note_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    note=db.query(Note).filter_by(id=note_id,workspace_id=workspace_id).first()
    if not note: raise HTTPException(404,'Note not found')
    return note
@router.put('/{note_id}', response_model=NoteOut)
async def update_note(workspace_id:int,note_id:int,data:NoteUpdate, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    note=db.query(Note).filter_by(id=note_id,workspace_id=workspace_id).first()
    if not note: raise HTTPException(404,'Note not found')
    db.add(NoteVersion(note_id=note.id,title=note.title,content=note.content,changed_by=user.id))
    if data.title is not None: note.title=data.title
    if data.content is not None: note.content=data.content
    note.updated_by=user.id; db.commit(); db.refresh(note)
    old=db.query(NoteVersion).filter(NoteVersion.note_id==note.id).order_by(NoteVersion.created_at.desc()).offset(5).all()
    for v in old: db.delete(v)
    db.commit()
    await manager.broadcast(workspace_id, {'type':'note_updated','note':{'id':note.id,'title':note.title,'content':note.content},'by':user.name}); return note
@router.delete('/{note_id}')
async def delete_note(workspace_id:int,note_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor'])
    note=db.query(Note).filter_by(id=note_id,workspace_id=workspace_id).first()
    if not note: raise HTTPException(404,'Note not found')
    db.delete(note); db.commit(); await manager.broadcast(workspace_id, {'type':'note_deleted','id':note_id}); return {'message':'Deleted'}
@router.get('/{note_id}/versions')
def versions(workspace_id:int,note_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    return db.query(NoteVersion).filter_by(note_id=note_id).order_by(NoteVersion.created_at.desc()).limit(5).all()
