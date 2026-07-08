"""Training record routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.action_detail import ActionDetail
from backend.models.training_record import TrainingRecord
from backend.schemas.training import (
    RecordListResponse,
    TrainingDetailOut,
    TrainingRecordOut,
    TrainingRecordWithDetails,
)

router = APIRouter(prefix="/api/records", tags=["records"])


@router.get("", response_model=RecordListResponse)
def list_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: int | None = None,
    db: Session = Depends(get_db),
) -> RecordListResponse:
    query = select(TrainingRecord)
    if user_id:
        query = query.where(TrainingRecord.user_id == user_id)

    total = db.execute(select(func.count()).select_from(query.subquery())).scalar() or 0
    records = db.execute(
        query.order_by(TrainingRecord.record_id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).scalars().all()

    return RecordListResponse(
        items=[TrainingRecordOut.model_validate(r) for r in records],
        total=int(total),
        page=page,
        page_size=page_size,
    )


@router.get("/{record_id}", response_model=TrainingRecordWithDetails)
def get_record(record_id: int, db: Session = Depends(get_db)) -> TrainingRecordWithDetails:
    record = db.get(TrainingRecord, record_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")

    details = db.execute(
        select(ActionDetail).where(ActionDetail.record_id == record_id)
    ).scalars().all()

    result = TrainingRecordWithDetails(
        record_id=record.record_id,
        user_id=record.user_id,
        start_time=record.start_time,
        end_time=record.end_time,
        total_count=record.total_count,
        total_calorie=record.total_calorie,
        avg_score=record.avg_score,
        details=[TrainingDetailOut.model_validate(d) for d in details],
    )
    return result
