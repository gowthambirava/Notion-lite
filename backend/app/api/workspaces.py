from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import secrets
from app.db.session import get_db
from app.models import Workspace, WorkspaceMember, Invitation, User
from app.schemas import WorkspaceCreate, WorkspaceOut, InviteCreate
from app.api.deps import get_current_user, require_role, get_role
router=APIRouter(prefix='/workspaces', tags=['Workspaces'])
@router.post('', response_model=WorkspaceOut)
def create_workspace(data:WorkspaceCreate, db:Session=Depends(get_db), user=Depends(get_current_user)):
    ws=Workspace(name=data.name, owner_id=user.id); db.add(ws); db.commit(); db.refresh(ws)
    db.add(WorkspaceMember(workspace_id=ws.id,user_id=user.id,role='owner')); db.commit(); ws.role='owner'; return ws
@router.get('', response_model=list[WorkspaceOut])
def list_workspaces(db:Session=Depends(get_db), user=Depends(get_current_user)):
    rows=db.query(Workspace, WorkspaceMember.role).join(WorkspaceMember, Workspace.id==WorkspaceMember.workspace_id).filter(WorkspaceMember.user_id==user.id).all()
    out=[]
    for ws,role in rows: ws.role=role; out.append(ws)
    return out
@router.post('/{workspace_id}/invite')
def invite(workspace_id:int, data:InviteCreate, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner'])
    if data.role not in ['editor','viewer']: raise HTTPException(400,'Role must be editor or viewer')
    inv=Invitation(workspace_id=workspace_id,email=data.email,role=data.role,token=secrets.token_urlsafe(24)); db.add(inv); db.commit(); db.refresh(inv)
    return {'message':'Mock invitation created','invite_token':inv.token,'accept_url':f'/api/workspaces/invitations/{inv.token}/accept'}
@router.post('/invitations/{token}/accept')
def accept(token:str, db:Session=Depends(get_db), user=Depends(get_current_user)):
    inv=db.query(Invitation).filter_by(token=token,status='pending').first()
    if not inv: raise HTTPException(404,'Invitation not found')
    if inv.email.lower()!=user.email.lower(): raise HTTPException(403,'Invitation email does not match your account')
    if not db.query(WorkspaceMember).filter_by(workspace_id=inv.workspace_id,user_id=user.id).first(): db.add(WorkspaceMember(workspace_id=inv.workspace_id,user_id=user.id,role=inv.role))
    inv.status='accepted'; db.commit(); return {'message':'Invitation accepted'}
@router.get('/{workspace_id}/members')
def members(workspace_id:int, db:Session=Depends(get_db), user=Depends(get_current_user)):
    require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
    rows=db.query(WorkspaceMember,User).join(User,User.id==WorkspaceMember.user_id).filter(WorkspaceMember.workspace_id==workspace_id).all()
    return [{'id':u.id,'name':u.name,'email':u.email,'role':m.role} for m,u in rows]
