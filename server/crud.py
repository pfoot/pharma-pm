from sqlalchemy.orm import Session, joinedload
from . import models, schemas
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

# User CRUD
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# Project CRUD
def get_projects(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Project)\
        .options(joinedload(models.Project.owner), joinedload(models.Project.members))\
        .offset(skip).limit(limit).all()

def create_project(db: Session, project: schemas.ProjectCreate, user_id: int):
    db_project = models.Project(**project.model_dump(), owner_id=user_id)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def get_project(db: Session, project_id: int):
    return db.query(models.Project)\
        .options(joinedload(models.Project.owner), joinedload(models.Project.members))\
        .filter(models.Project.id == project_id).first()

def add_project_member(db: Session, project_id: int, user_id: int):
    project = get_project(db, project_id)
    user = get_user(db, user_id)
    if project and user:
        if user not in project.members:
            project.members.append(user)
            db.commit()
            db.refresh(project)
    return project

def update_project(db: Session, project_id: int, project_update: schemas.ProjectUpdate):
    db_project = get_project(db, project_id)
    if db_project:
        update_data = project_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_project, field, value)
        db.commit()
        db.refresh(db_project)
    return db_project

def delete_project(db: Session, project_id: int) -> bool:
    db_project = get_project(db, project_id)
    if db_project:
        db.delete(db_project)
        db.commit()
        return True
    return False

# --- Meeting CRUD ---
def create_meeting(db: Session, meeting: schemas.MeetingCreate):
    db_meeting = models.Meeting(**meeting.model_dump())
    db.add(db_meeting)
    db.commit()
    db.refresh(db_meeting)
    return db_meeting

def get_meetings_by_project(db: Session, project_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.Meeting)\
        .options(joinedload(models.Meeting.action_items))\
        .filter(models.Meeting.project_id == project_id).offset(skip).limit(limit).all()

def create_action_item(db: Session, action_item: schemas.ActionItemCreate, meeting_id: int):
    db_item = models.ActionItem(**action_item.model_dump(), meeting_id=meeting_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

def get_meeting(db: Session, meeting_id: int):
    return db.query(models.Meeting).filter(models.Meeting.id == meeting_id).first()

def update_meeting(db: Session, meeting_id: int, title: str = None, content: str = None):
    db_meeting = get_meeting(db, meeting_id)
    if db_meeting:
        if title is not None:
            db_meeting.title = title
        if content is not None:
            db_meeting.content = content
        db.commit()
        db.refresh(db_meeting)
    return db_meeting

def delete_meeting(db: Session, meeting_id: int) -> bool:
    db_meeting = get_meeting(db, meeting_id)
    if db_meeting:
        db.delete(db_meeting)
        db.commit()
        return True
    return False

def get_action_item(db: Session, action_item_id: int):
    return db.query(models.ActionItem).filter(models.ActionItem.id == action_item_id).first()

def update_action_item(db: Session, action_item_id: int, is_completed: bool = None, content: str = None):
    db_item = get_action_item(db, action_item_id)
    if db_item:
        if is_completed is not None:
            db_item.is_completed = is_completed
        if content is not None:
            db_item.content = content
        db.commit()
        db.refresh(db_item)
    return db_item

def delete_action_item(db: Session, action_item_id: int) -> bool:
    db_item = get_action_item(db, action_item_id)
    if db_item:
        db.delete(db_item)
        db.commit()
        return True
    return False

# --- Feed CRUD ---
def create_post(db: Session, post: schemas.PostCreate, user_id: int):
    db_post = models.Post(**post.model_dump(), user_id=user_id)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def get_posts_by_project(db: Session, project_id: int, skip: int = 0, limit: int = 50):
    return db.query(models.Post)\
        .options(joinedload(models.Post.author), joinedload(models.Post.comments).joinedload(models.Comment.author))\
        .filter(models.Post.project_id == project_id)\
        .order_by(models.Post.created_at.desc()).offset(skip).limit(limit).all()

def create_comment(db: Session, comment: schemas.CommentCreate, user_id: int):
    db_comment = models.Comment(**comment.model_dump(), user_id=user_id)
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment

def get_post(db: Session, post_id: int):
    return db.query(models.Post).filter(models.Post.id == post_id).first()

def update_post(db: Session, post_id: int, content: str):
    db_post = get_post(db, post_id)
    if db_post:
        db_post.content = content
        db.commit()
        db.refresh(db_post)
    return db_post

def delete_post(db: Session, post_id: int) -> bool:
    db_post = get_post(db, post_id)
    if db_post:
        db.delete(db_post)
        db.commit()
        return True
    return False

def get_comment(db: Session, comment_id: int):
    return db.query(models.Comment).filter(models.Comment.id == comment_id).first()

def delete_comment(db: Session, comment_id: int) -> bool:
    db_comment = get_comment(db, comment_id)
    if db_comment:
        db.delete(db_comment)
        db.commit()
        return True
    return False

# --- File CRUD ---
def create_file(db: Session, file: schemas.FileCreate, user_id: int):
    # Check for existing file to increment version? For now simple insert
    db_file = models.File(**file.model_dump(), uploader_id=user_id)
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

def get_files_by_project(db: Session, project_id: int, skip: int = 0, limit: int = 100):
    return db.query(models.File)\
        .options(joinedload(models.File.uploader))\
        .filter(models.File.project_id == project_id)\
        .order_by(models.File.uploaded_at.desc()).offset(skip).limit(limit).all()

def get_file(db: Session, file_id: int):
    return db.query(models.File).filter(models.File.id == file_id).first()

def delete_file(db: Session, file_id: int) -> bool:
    db_file = get_file(db, file_id)
    if db_file:
        db.delete(db_file)
        db.commit()
        return True
    return False
