from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app import models


class AnalyticsService:
    @staticmethod
    def get_dashboard_summary(db: Session, user_id: int) -> dict:
        base_query = db.query(models.MonitoredAPI).filter(models.MonitoredAPI.owner_id == user_id)
        total = base_query.count()
        active = base_query.filter(models.MonitoredAPI.is_active.is_(True)).count()

        latest_logs_subquery = (
            db.query(
                models.MonitoringLog.api_id.label("api_id"),
                func.max(models.MonitoringLog.checked_at).label("latest_checked_at"),
            )
            .join(models.MonitoredAPI, models.MonitoredAPI.id == models.MonitoringLog.api_id)
            .filter(models.MonitoredAPI.owner_id == user_id)
            .group_by(models.MonitoringLog.api_id)
            .subquery()
        )

        latest_logs = (
            db.query(models.MonitoringLog)
            .join(
                latest_logs_subquery,
                (models.MonitoringLog.api_id == latest_logs_subquery.c.api_id)
                & (models.MonitoringLog.checked_at == latest_logs_subquery.c.latest_checked_at),
            )
            .all()
        )

        failed_apis = sum(1 for log in latest_logs if not log.success)
        avg_response = db.query(func.coalesce(func.avg(models.MonitoringLog.response_time), 0.0)).join(models.MonitoredAPI).filter(models.MonitoredAPI.owner_id == user_id).scalar() or 0.0
        uptime_percentage = 100.0 if total == 0 else round(((total - failed_apis) / total) * 100, 2)

        return {
            "total_monitored_apis": total,
            "active_apis": active,
            "failed_apis": failed_apis,
            "average_response_time": round(float(avg_response), 2),
            "uptime_percentage": uptime_percentage,
        }

    @staticmethod
    def get_monitoring_trends(db: Session, user_id: int, days: int = 14) -> dict:
        window_start = datetime.utcnow() - timedelta(days=days)
        logs = (
            db.query(models.MonitoringLog)
            .join(models.MonitoredAPI)
            .filter(models.MonitoredAPI.owner_id == user_id)
            .filter(models.MonitoringLog.checked_at >= window_start)
            .order_by(models.MonitoringLog.checked_at.asc())
            .all()
        )

        grouped: dict[str, dict[str, float | int]] = {}
        for log in logs:
            label = log.checked_at.strftime("%b %d")
            bucket = grouped.setdefault(label, {"response_total": 0.0, "response_count": 0, "failures": 0, "success": 0, "total": 0})
            bucket["total"] += 1
            if log.success:
                bucket["success"] += 1
            else:
                bucket["failures"] += 1
            if log.response_time is not None:
                bucket["response_total"] += float(log.response_time)
                bucket["response_count"] += 1

        labels = list(grouped.keys())
        response_times = [round((bucket["response_total"] / bucket["response_count"]) if bucket["response_count"] else 0.0, 2) for bucket in grouped.values()]
        failures = [int(bucket["failures"]) for bucket in grouped.values()]
        uptime = [round(((bucket["success"] / bucket["total"]) * 100) if bucket["total"] else 100.0, 2) for bucket in grouped.values()]

        return {
            "labels": labels,
            "response_times": response_times,
            "failures": failures,
            "uptime": uptime,
        }
