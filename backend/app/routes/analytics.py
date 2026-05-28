from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.api import DashboardAnalyticsOut, MonitoringTrendsOut
from app.services.analytics import AnalyticsService

router = APIRouter()


@router.get("/summary", response_model=DashboardAnalyticsOut)
def summary(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return AnalyticsService.get_dashboard_summary(db, current_user.id)


@router.get("/trends", response_model=MonitoringTrendsOut)
def trends(days: int = 14, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    days = max(3, min(days, 90))
    return AnalyticsService.get_monitoring_trends(db, current_user.id, days=days)
