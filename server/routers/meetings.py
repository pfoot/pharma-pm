from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, models, schemas
from ..database import get_db
from ..auth import get_current_user

router = APIRouter(
    prefix="/meetings",
    tags=["meetings"],
    responses={404: {"description": "Not found"}},
)

@router.post("/", response_model=schemas.Meeting)
def create_meeting(
    meeting: schemas.MeetingCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return crud.create_meeting(db=db, meeting=meeting)

@router.get("/project/{project_id}", response_model=List[schemas.Meeting])
def read_project_meetings(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = crud.get_project(db, project_id=project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_meetings_by_project(db, project_id=project_id, skip=skip, limit=limit)

@router.get("/{meeting_id}", response_model=schemas.Meeting)
def read_meeting(
    meeting_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_meeting = crud.get_meeting(db, meeting_id=meeting_id)
    if db_meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return db_meeting

@router.put("/{meeting_id}", response_model=schemas.Meeting)
def update_meeting(
    meeting_id: int,
    title: str = None,
    content: str = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_meeting = crud.get_meeting(db, meeting_id=meeting_id)
    if db_meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return crud.update_meeting(db=db, meeting_id=meeting_id, title=title, content=content)

@router.delete("/{meeting_id}")
def delete_meeting(
    meeting_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_meeting = crud.get_meeting(db, meeting_id=meeting_id)
    if db_meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    crud.delete_meeting(db=db, meeting_id=meeting_id)
    return {"message": "Meeting deleted successfully"}

@router.post("/{meeting_id}/action-items", response_model=schemas.ActionItem)
def create_action_item(
    meeting_id: int,
    item: schemas.ActionItemCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_meeting = crud.get_meeting(db, meeting_id=meeting_id)
    if db_meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return crud.create_action_item(db=db, action_item=item, meeting_id=meeting_id)

@router.put("/action-items/{action_item_id}", response_model=schemas.ActionItem)
def update_action_item(
    action_item_id: int,
    is_completed: bool = None,
    content: str = None,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_item = crud.get_action_item(db, action_item_id=action_item_id)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Action item not found")
    return crud.update_action_item(db=db, action_item_id=action_item_id, is_completed=is_completed, content=content)

@router.delete("/action-items/{action_item_id}")
def delete_action_item(
    action_item_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_item = crud.get_action_item(db, action_item_id=action_item_id)
    if db_item is None:
        raise HTTPException(status_code=404, detail="Action item not found")
    crud.delete_action_item(db=db, action_item_id=action_item_id)
    return {"message": "Action item deleted successfully"}
