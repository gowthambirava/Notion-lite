from fastapi import WebSocket
from collections import defaultdict
class ConnectionManager:
    def __init__(self):
        self.rooms=defaultdict(list); self.users=defaultdict(dict)
    async def connect(self, ws:WebSocket, workspace_id:int, user):
        await ws.accept(); self.rooms[workspace_id].append(ws); self.users[workspace_id][ws]={'id':user.id,'name':user.name,'email':user.email}; await self.broadcast_presence(workspace_id)
    async def disconnect(self, ws:WebSocket, workspace_id:int):
        if ws in self.rooms[workspace_id]: self.rooms[workspace_id].remove(ws)
        self.users[workspace_id].pop(ws,None); await self.broadcast_presence(workspace_id)
    async def broadcast(self, workspace_id:int, data:dict):
        dead=[]
        for ws in list(self.rooms[workspace_id]):
            try: await ws.send_json(data)
            except Exception: dead.append(ws)
        for ws in dead: await self.disconnect(ws, workspace_id)
    async def broadcast_presence(self, workspace_id:int):
        await self.broadcast(workspace_id, {'type':'presence','users':list(self.users[workspace_id].values())})
manager=ConnectionManager()
