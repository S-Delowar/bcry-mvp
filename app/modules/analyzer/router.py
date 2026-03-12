from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated

from app.core.database import get_db
from app.modules.auth.models import User
from app.modules.auth.router import get_current_user_dependency
from app.modules.analyzer import schemas, services

router = APIRouter()

@router.post("/analyze", response_model=schemas.CryLogResponse, status_code=201)
async def analyze_cry(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db)
):
    """
    Uploads an audio file, analyzes it with Gemini 2.5 Flash, saves it, and deletes from Google servers.
    """
    log = await services.analyze_and_save_cry(db, file, current_user.id)
    return log

@router.get("/history", response_model=list[schemas.CryLogResponse])
async def get_history(
    current_user: User = Depends(get_current_user_dependency),
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieves the authenticated user's past cry logs in descending chronological order.
    """
    history = await services.get_user_history(db, current_user.id)
    return history
