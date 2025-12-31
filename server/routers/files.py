from fastapi import APIRouter, Depends, HTTPException, UploadFile, File as FastAPIFile, Request
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
import re
from .. import crud, schemas, models
from ..database import get_db
from ..auth import get_current_user
from ..rate_limit import limiter

router = APIRouter(
    prefix="/files",
    tags=["files"],
    responses={404: {"description": "Not found"}},
)

UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB limit
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".png", ".jpg", ".jpeg", ".gif"}

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal and other attacks."""
    # Get just the filename, stripping any path components
    filename = os.path.basename(filename)
    # Remove any null bytes
    filename = filename.replace('\x00', '')
    # Replace potentially dangerous characters
    filename = re.sub(r'[^\w\s\-\.]', '_', filename)
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    return filename

def validate_file_extension(filename: str) -> bool:
    """Check if file extension is allowed."""
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS

@router.post("/upload", response_model=schemas.File)
@limiter.limit("10/minute")  # Limit file uploads
def upload_file(
    request: Request,
    project_id: int,
    file: UploadFile = FastAPIFile(...),
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file extension
    if not validate_file_extension(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Sanitize filename and generate unique name to prevent overwrites
    safe_filename = sanitize_filename(file.filename)
    unique_filename = f"{uuid.uuid4().hex}_{safe_filename}"
    file_location = os.path.join(UPLOAD_DIR, unique_filename)

    # Verify the final path is still within UPLOAD_DIR (defense in depth)
    abs_upload_dir = os.path.abspath(UPLOAD_DIR)
    abs_file_path = os.path.abspath(file_location)
    if not abs_file_path.startswith(abs_upload_dir):
        raise HTTPException(status_code=400, detail="Invalid filename")

    # Check file size by reading in chunks
    file_size = 0
    with open(file_location, "wb") as file_object:
        while chunk := file.file.read(8192):
            file_size += len(chunk)
            if file_size > MAX_FILE_SIZE:
                file_object.close()
                os.remove(file_location)
                raise HTTPException(
                    status_code=413,
                    detail=f"File too large. Maximum size is {MAX_FILE_SIZE // (1024*1024)}MB"
                )
            file_object.write(chunk)

    # Create DB entry with original filename for display
    file_data = schemas.FileCreate(
        filename=safe_filename,
        project_id=project_id,
        file_url=file_location
    )
    return crud.create_file(db=db, file=file_data, user_id=current_user.id)

@router.get("/project/{project_id}", response_model=List[schemas.File])
def read_project_files(
    project_id: int,
    skip: int = 0,
    limit: int = 100,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    project = crud.get_project(db, project_id=project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_files_by_project(db, project_id=project_id, skip=skip, limit=limit)

@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_file = crud.get_file(db, file_id=file_id)
    if db_file is None:
        raise HTTPException(status_code=404, detail="File not found")
    if db_file.uploader_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this file")

    # Delete file from disk
    if os.path.exists(db_file.file_url):
        os.remove(db_file.file_url)

    crud.delete_file(db=db, file_id=file_id)
    return {"message": "File deleted successfully"}
