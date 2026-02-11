import os
import uuid
from fastapi import UploadFile, HTTPException
import shutil

UPLOAD_DIRECTORY = "uploads"
ASSIGNMENT_FILES_DIR = f"{UPLOAD_DIRECTORY}/assignments"

os.makedirs(ASSIGNMENT_FILES_DIR, exist_ok=True)

class FileHandler:
    @staticmethod
    async def save_upload_file(file: UploadFile, assignment_id: int) -> str:
        try:
            file_extension = os.path.splitext(file.filename)[1]
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            assignment_dir = f"{ASSIGNMENT_FILES_DIR}/{assignment_id}"
            os.makedirs(assignment_dir, exist_ok=True)
            
            file_path = f"{assignment_dir}/{unique_filename}"
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            return file_path
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    @staticmethod
    def get_allowed_extensions() -> list:
        return ['.pdf', '.txt', '.doc', '.docx', '.zip', '.jpg', '.png']
    
    @staticmethod
    def validate_file_type(filename: str) -> bool:
        allowed_extensions = FileHandler.get_allowed_extensions()
        file_extension = os.path.splitext(filename)[1].lower()
        return file_extension in allowed_extensions
