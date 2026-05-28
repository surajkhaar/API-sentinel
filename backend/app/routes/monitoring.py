from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.api import MonitoringLogOut
from app import models

router = APIRouter()


@router.get("/logs", response_model=list[MonitoringLogOut])
def list_logs(api_id: Optional[int] = None, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    query = db.query(models.MonitoringLog).join(models.MonitoredAPI).filter(models.MonitoredAPI.owner_id == current_user.id)
    if api_id is not None:
        query = query.filter(models.MonitoringLog.api_id == api_id)
    return query.order_by(models.MonitoringLog.checked_at.desc()).limit(200).all()
