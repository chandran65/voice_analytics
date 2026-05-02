# app.py (FastAPI Server)
import os
from datetime import datetime
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Response, status
from loguru import logger
from pydantic import BaseModel
from sqlalchemy.orm import Session

import database
import models
from src import analyze_call, analyze_call_audio, call_quality_analysis
from transcribe import get_srt, get_transcript

load_dotenv(".env")

DATA_FOLDER = os.getenv("DATA_FOLDER")
os.makedirs(DATA_FOLDER, exist_ok=True)

# Create tables
models.Base.metadata.create_all(bind=database.engine)


class FilePath(BaseModel):
    path: str


app = FastAPI(title="Unimoni API", version="1.0.0")


# Function to create tables on startup (only if they don't exist)
@app.on_event("startup")
def on_startup():
    models.Base.metadata.create_all(bind=database.engine)


# Dependency injection for getting the database session
def get_db_session():
    yield from database.get_db()


@app.get("/")
def read_root():
    """Root endpoint"""
    return {"message": "Welcome to Unimoni API", "status": "running"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# def process_file_logic(file_path: str , db: Session):
#     logger.info(f"Transcribing file: {file_path}")
#     transcript,language = get_transcript(file_path)
#     srt = get_srt(transcript)
#     logger.info(f"srt = {srt[:100]}")
#     result = analyze_call(srt)
#     logger.info(f"result = {result}")

#     # Get the current datetime object
#     now = datetime.now()
#     formatted_date = now.strftime("%d-%m-%Y")
#     formatted_time = now.strftime("%H:%M")


#     db_item = models.Item(
#         audio_file_name=Path(file_path).name,
#         language=language,
#         date=formatted_date,
#         time=formatted_time,
#         requirement=result["requirement"],
#         summary=result["summary"],
#         )

#     db.add(db_item)

#     return {"status": "success", "file": file_path}


def process_file_logic(file_path: str, db: Session):
    # Run audio analysis
    result = analyze_call_audio(file_path)
    score_result = call_quality_analysis(result)

    # Logging
    logger.info("score_result: %s", score_result)
    logger.info(f"score_result_type: {type(score_result)}")

    # Current datetime
    now = datetime.now()
    formatted_date = now.strftime("%d-%m-%Y")
    formatted_time = now.strftime("%H:%M")

    print(f"req_result: {score_result}")
    audio_file_name = os.path.basename(file_path)
    logger.info(f"audio_file_name: {audio_file_name}")
    print(f"audio_file_name: {audio_file_name}")
    #  ZO - East India _Z_ West Bengala _r_ Bhubaneshwar 1 _b_ E_u_.wav
    zone_name = audio_file_name.split("_z_")[0]
    logger.info(f"zone_name: {zone_name}")
    region_name = audio_file_name.split("_z_")[1].split("_r_")[0]
    logger.info(f"region_name: {region_name}")
    branch_name = audio_file_name.split("_r_")[1].split("_b_")[0]
    logger.info(f"branch_name: {branch_name}")
    user_name = audio_file_name.split("_b_")[1].split("_u_")[0]
    logger.info(f"user_name: {user_name}")
    print(
        f"zone_name: {zone_name}, region_name: {region_name}, branch_name: {branch_name}, user_name: {user_name}"
    )
    logger.info(
        f"zone_name: {zone_name}, region_name: {region_name}, branch_name: {branch_name}, user_name: {user_name}"
    )
    # Create DB Item
    db_item = models.Item(
        # New analysis fields from result
        transcript_in_speaker_language=result["transcript_in_speaker_language"],
        call_summary=result["call_summary"],
        transcript_language=result["transcript_language"],
        emotion_of_agent=result["emotion_of_agent"],
        emotion_of_client=result["emotion_of_client"],
        requirement=result["requirement"],
        # Metadata fields
        zone=zone_name,
        region=region_name,
        branch=branch_name,
        user=user_name,
        audio_file_name=audio_file_name,
        date=formatted_date,
        time=formatted_time,
        # Scoring fields (JSON keys 100% matched)
        Opening_and_instroduction=score_result.Opening_and_instroduction,
        Opening_and_instroduction_reason=score_result.Opening_and_instroduction_reason,
        Opening_and_instroduction_max_score=score_result.Opening_and_instroduction_max_score,
        Active_listening_and_understanding=score_result.Active_listening_and_understanding,
        Active_listening_and_understanding_reason=score_result.Active_listening_and_understanding_reason,
        Active_listening_and_understanding_max_score=score_result.Active_listening_and_understanding_max_score,
        Product_or_process_knowledge=score_result.Product_or_process_knowledge,
        Product_or_process_knowledge_reason=score_result.Product_or_process_knowledge_reason,
        Product_or_process_knowledge_max_score=score_result.Product_or_process_knowledge_max_score,
        Tone_and_attitude=score_result.Tone_and_attitude,
        Tone_and_attitude_reason=score_result.Tone_and_attitude_reason,
        Tone_and_attitude_max_score=score_result.Tone_and_attitude_max_score,
        Problem_resolution=score_result.Problem_resolution,
        Problem_resolution_reason=score_result.Problem_resolution_reason,
        Problem_resolution_max_score=score_result.Problem_resolution_max_score,
        Objection_handling=score_result.Objection_handling,
        Objection_handling_reason=score_result.Objection_handling_reason,
        Objection_handling_max_score=score_result.Objection_handling_max_score,
        Professionalism_and_etiquette=score_result.Professionalism_and_etiquette,
        Professionalism_and_etiquette_reason=score_result.Professionalism_and_etiquette_reason,
        Professionalism_and_etiquette_max_score=score_result.Professionalism_and_etiquette_max_score,
        Cross_selling=score_result.Cross_selling,
        Cross_selling_reason=score_result.Cross_selling_reason,
        Cross_selling_max_score=score_result.Cross_selling_max_score,
        Wrap_up_and_next_steps=score_result.Wrap_up_and_next_steps,
        Wrap_up_and_next_steps_reason=score_result.Wrap_up_and_next_steps_reason,
        Wrap_up_and_next_steps_max_score=score_result.Wrap_up_and_next_steps_max_score,
        Total_score=score_result.Total_score,
        Overall_feedback=score_result.Overall_feedback,
        Total_max_score=score_result.Total_max_score,
    )

    # Save to database
    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    return {"status": "success", "file": file_path}


@app.post("/process-file")
async def process_new_file(
    file_request: FilePath, db: Session = Depends(get_db_session)
):
    result = process_file_logic(
        file_path=file_request.path, db=db
    )  # 👈 Pass the session

    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database error during file processing: {e}")
        raise HTTPException(
            status_code=500,
            detail="Database operation failed after file processing.",
        )

    return result


### Endpoints ###

# # Add an item (POST)
# @app.post("/items/", response_model=models.ItemRead, status_code=status.HTTP_201_CREATED)
# def create_item(item: models.ItemCreate, db: Session = Depends(get_db_session)):
#     # db_item = models.Item(
#     #     audio_file_name=item.audio_file_name,
#     #     language=item.language,
#     #     date=item.date,
#     #     time=item.time,
#     #     requirement=item.requirement,
#     #     summary=item.summary,
#     #     )

#     db_item = models.Item(
#         # New analysis fields from the 'result' dictionary
#         transcript_in_speaker_language=result["transcript_in_speaker_language"],
#         call_summary=result["call_summary"],
#         transcript_language=result["transcript_language"],
#         emotion_of_agent=result["emotion_of_agent"],
#         emotion_of_client=result["emotion_of_client"],
#         requirement=result["requirement"],

#         # Retained metadata fields (Optional: uncomment if you kept them in the Item model)
#         audio_file_name=os.path.basename(file_path),
#         date=formatted_date,
#         time=formatted_time,
#     )

#     db.add(db_item)
#     db.commit()
#     db.refresh(db_item) # Refresh to get the generated ID from the database
#     return db_item


# Read all items (GET)
@app.get("/items/", response_model=List[models.ItemRead])
def read_items(db: Session = Depends(get_db_session)):
    items = db.query(models.Item).all()
    return items


# Delete an item by ID (DELETE)
@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db_session)):
    item = db.query(models.Item).filter(models.Item.id == item_id).first()

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Item not found"
        )

    db.delete(item)
    db.commit()

    # Return a 204 No Content status on successful deletion
    return Response(status_code=status.HTTP_204_NO_CONTENT)
