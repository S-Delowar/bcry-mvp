import os
import json
import uuid
import tempfile
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc
from google import genai
from google.genai import types

from app.core.config import settings
from app.modules.analyzer.models import CryLog
from app.modules.analyzer.schemas import AnalyzeResponse

client = genai.Client(api_key=settings.GEMINI_API_KEY)

async def analyze_and_save_cry(db: AsyncSession, file: UploadFile, user_id: int) -> CryLog:
    # Validate the file type (basic)
    if not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Only audio files are supported.")

    # Save to a temporary file
    ext = os.path.splitext(file.filename)[1] or ".m4a"
    temp_filename = f"cry_audio_{uuid.uuid4()}{ext}"
    temp_path = os.path.join(tempfile.gettempdir(), temp_filename)
    
    try:
        with open(temp_path, "wb") as f:
            f.write(await file.read())

        gemini_file = None
        try:
            # Upload File to Gemini
            gemini_file = client.files.upload(file=temp_path)

            prompt = (
                "You are an AI baby cry classification expert. Listen to the following audio of an infant crying. "
                "Classify the likely cause into EXACTLY one of the following categories: "
                "Hunger, Pain, Sleepiness, Colic, Discomfort. "
                "Return a structured JSON object with three keys: 'reason' (string, strict categorical match), "
                "'confidence' (float between 0.0 and 1.0), and 'recommendation' (short actionable string). "
                "Do NOT wrap the JSON output in markdown formatting."
            )

            # Prompt the model with JSON configuration
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=[gemini_file, prompt],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            
            # Parse response
            raw_text = response.text.strip()
            # Handle potential markdown wrappers if the model misbehaves despite instruction
            if raw_text.startswith("```json"):
                raw_text = raw_text.replace("```json", "", 1).replace("```", "")
            
            result_dict = json.loads(raw_text)
            parsed_result = AnalyzeResponse(**result_dict)

            # Save to Database
            cry_log = CryLog(
                user_id=user_id,
                reason=parsed_result.reason,
                confidence=parsed_result.confidence,
                recommendation=parsed_result.recommendation
            )
            db.add(cry_log)
            await db.commit()
            await db.refresh(cry_log)

            return cry_log

        finally:
            if gemini_file:
                # Always delete the file from Google's servers
                client.files.delete(name=gemini_file.name)
    finally:
        # Cleanup temporary file locally
        if os.path.exists(temp_path):
            os.remove(temp_path)

async def get_user_history(db: AsyncSession, user_id: int) -> list[CryLog]:
    stmt = (
        select(CryLog)
        .where(CryLog.user_id == user_id)
        .order_by(desc(CryLog.created_at))
    )
    result = await db.execute(stmt)
    return result.scalars().all()
