from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.db.session import Base, engine, SessionLocal
from app.models import User
from app.core.security import decode_token
from app.api import auth, workspaces, notes, tasks, search_comments
from app.api.deps import require_role
from app.websocket.manager import manager
Base.metadata.create_all(bind=engine)
app=FastAPI(title='Notion Lite Real-Time API')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])
app.include_router(auth.router, prefix='/api')
app.include_router(workspaces.router, prefix='/api')
app.include_router(notes.router, prefix='/api')
app.include_router(tasks.router, prefix='/api')
app.include_router(search_comments.router, prefix='/api')
@app.get('/')
def root(): return {'message':'Notion Lite API running','docs':'/docs'}
@app.websocket('/ws/workspaces/{workspace_id}')
async def websocket_endpoint(ws:WebSocket, workspace_id:int, token:str=Query(...)):
    db:Session=SessionLocal(); user=None
    try:
        payload=decode_token(token)
        if not payload: await ws.close(code=1008); return
        user=db.query(User).filter(User.id==int(payload.get('sub'))).first()
        if not user: await ws.close(code=1008); return
        require_role(db, workspace_id, user.id, ['owner','editor','viewer'])
        await manager.connect(ws, workspace_id, user)
        while True:
            data=await ws.receive_json()
            if data.get('type')=='ping': await ws.send_json({'type':'pong'})
            elif data.get('type')=='note_editing': await manager.broadcast(workspace_id, {'type':'note_editing','note_id':data.get('note_id'),'user':user.name})
    except WebSocketDisconnect:
        if user: await manager.disconnect(ws, workspace_id)
    except Exception:
        try: await ws.close(code=1011)
        except Exception: pass
    finally: db.close()
