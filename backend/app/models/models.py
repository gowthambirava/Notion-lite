from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base
class User(Base):
    __tablename__='users'; id=Column(Integer,primary_key=True,index=True); name=Column(String(100),nullable=False); email=Column(String(255),unique=True,index=True,nullable=False); hashed_password=Column(String(255),nullable=False); created_at=Column(DateTime,default=datetime.utcnow)
class Workspace(Base):
    __tablename__='workspaces'; id=Column(Integer,primary_key=True,index=True); name=Column(String(150),nullable=False); owner_id=Column(Integer,ForeignKey('users.id'),nullable=False); created_at=Column(DateTime,default=datetime.utcnow); owner=relationship('User'); members=relationship('WorkspaceMember',cascade='all, delete-orphan')
class WorkspaceMember(Base):
    __tablename__='workspace_members'; id=Column(Integer,primary_key=True,index=True); workspace_id=Column(Integer,ForeignKey('workspaces.id',ondelete='CASCADE'),nullable=False); user_id=Column(Integer,ForeignKey('users.id',ondelete='CASCADE'),nullable=False); role=Column(String(20),nullable=False,default='viewer'); created_at=Column(DateTime,default=datetime.utcnow); user=relationship('User'); __table_args__=(UniqueConstraint('workspace_id','user_id',name='uq_workspace_user'),)
class Invitation(Base):
    __tablename__='invitations'; id=Column(Integer,primary_key=True,index=True); workspace_id=Column(Integer,ForeignKey('workspaces.id',ondelete='CASCADE'),nullable=False); email=Column(String(255),nullable=False); role=Column(String(20),nullable=False,default='viewer'); status=Column(String(20),default='pending'); token=Column(String(255),unique=True,index=True,nullable=False); created_at=Column(DateTime,default=datetime.utcnow)
class Note(Base):
    __tablename__='notes'; id=Column(Integer,primary_key=True,index=True); workspace_id=Column(Integer,ForeignKey('workspaces.id',ondelete='CASCADE'),nullable=False); title=Column(String(200),nullable=False); content=Column(Text,default=''); updated_by=Column(Integer,ForeignKey('users.id'),nullable=True); created_at=Column(DateTime,default=datetime.utcnow); updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow)
class NoteVersion(Base):
    __tablename__='note_versions'; id=Column(Integer,primary_key=True,index=True); note_id=Column(Integer,ForeignKey('notes.id',ondelete='CASCADE'),nullable=False); content=Column(Text,default=''); title=Column(String(200),nullable=False); changed_by=Column(Integer,ForeignKey('users.id'),nullable=True); created_at=Column(DateTime,default=datetime.utcnow)
class Task(Base):
    __tablename__='tasks'; id=Column(Integer,primary_key=True,index=True); workspace_id=Column(Integer,ForeignKey('workspaces.id',ondelete='CASCADE'),nullable=False); title=Column(String(200),nullable=False); description=Column(Text,default=''); status=Column(String(30),default='todo'); position=Column(Integer,default=0); created_by=Column(Integer,ForeignKey('users.id'),nullable=False); created_at=Column(DateTime,default=datetime.utcnow); updated_at=Column(DateTime,default=datetime.utcnow,onupdate=datetime.utcnow)
class Comment(Base):
    __tablename__='comments'; id=Column(Integer,primary_key=True,index=True); target_type=Column(String(20),nullable=False); target_id=Column(Integer,nullable=False); user_id=Column(Integer,ForeignKey('users.id'),nullable=False); body=Column(Text,nullable=False); created_at=Column(DateTime,default=datetime.utcnow)
