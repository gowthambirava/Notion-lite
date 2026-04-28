from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
class UserCreate(BaseModel): name:str=Field(min_length=2); email:EmailStr; password:str=Field(min_length=6, max_length=72)
class Login(BaseModel): email:EmailStr; password:str
class UserOut(BaseModel): id:int; name:str; email:EmailStr
class Token(BaseModel): access_token:str; token_type:str='bearer'; user:UserOut
class WorkspaceCreate(BaseModel): name:str=Field(min_length=2)
class WorkspaceOut(BaseModel): id:int; name:str; owner_id:int; role:Optional[str]=None
class InviteCreate(BaseModel): email:EmailStr; role:str='viewer'
class NoteCreate(BaseModel): title:str=Field(min_length=1); content:str=''
class NoteUpdate(BaseModel): title:Optional[str]=None; content:Optional[str]=None
class NoteOut(BaseModel): id:int; workspace_id:int; title:str; content:str; updated_at:datetime
class TaskCreate(BaseModel): title:str=Field(min_length=1); description:str=''; status:str='todo'; position:int=0
class TaskUpdate(BaseModel): title:Optional[str]=None; description:Optional[str]=None; status:Optional[str]=None; position:Optional[int]=None
class TaskOut(BaseModel): id:int; workspace_id:int; title:str; description:str; status:str; position:int
class CommentCreate(BaseModel): target_type:str; target_id:int; body:str=Field(min_length=1)
