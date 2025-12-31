from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from .models import UserRole, ProjectStatus, ProjectPhase, TrafficLight

# Use schemas Ids to avoid circular dependencies if needed, but for now simple structure

class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)
    role: UserRole = UserRole.RESEARCHER
    is_active: Optional[bool] = True

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

class User(UserBase):
    id: int
    
    class Config:
        from_attributes = True

class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: ProjectStatus = ProjectStatus.PREP
    phase: ProjectPhase = ProjectPhase.DISCOVERY
    traffic_light: TrafficLight = TrafficLight.GREEN

class ProjectCreate(ProjectBase):
    pass

class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[ProjectStatus] = None
    phase: Optional[ProjectPhase] = None
    traffic_light: Optional[TrafficLight] = None

class Project(ProjectBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    owner: User
    members: List[User] = []

    class Config:
        from_attributes = True

class ProjectMemberAdd(BaseModel):
    user_id: int

# --- Meeting Schemas ---
class ActionItemBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)
    is_completed: bool = False
    due_date: Optional[datetime] = None
    assignee_id: Optional[int] = None

class ActionItemCreate(ActionItemBase):
    pass

class ActionItem(ActionItemBase):
    id: int
    meeting_id: int

    class Config:
        from_attributes = True

class MeetingBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    date: datetime
    content: Optional[str] = Field(None, max_length=10000)

class MeetingCreate(MeetingBase):
    project_id: int

class Meeting(MeetingBase):
    id: int
    project_id: int
    action_items: List[ActionItem] = []

    class Config:
        from_attributes = True

# --- Feed Schemas ---
class CommentBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)

class CommentCreate(CommentBase):
    post_id: int

class Comment(CommentBase):
    id: int
    user_id: int
    created_at: datetime
    author: Optional[UserBase] = None # Simplified

    class Config:
        from_attributes = True

class PostBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)

class PostCreate(PostBase):
    project_id: int

class Post(PostBase):
    id: int
    user_id: int
    project_id: int
    created_at: datetime
    author: Optional[UserBase] = None
    comments: List[Comment] = []

    class Config:
        from_attributes = True

# --- File Schemas ---
class FileBase(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=500)

class FileCreate(FileBase):
    project_id: int
    file_url: str = Field(..., max_length=500) 

class File(FileBase):
    id: int
    file_url: str
    version: int
    uploaded_at: datetime
    uploader_id: int
    project_id: int
    uploader: Optional[UserBase] = None

    class Config:
        from_attributes = True
