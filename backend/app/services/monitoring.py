from __future__ import annotations

from datetime import datetime
from typing import Iterable

import httpx
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app import models
from app.services.logging import get_logger
from app.services.notifications import NotificationService

logger = get_logger(__name__)


class MonitoringService:
    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler(timezone="UTC", job_defaults={"coalesce": True, "max_instances": 1, "misfire_grace_time": 30})
        self._started = False

    def start(self) -> None:
        if not self._started:
            logger.info("Starting monitoring scheduler")
            self.scheduler.start()
            self._started = True

    def shutdown(self) -> None:
        if self._started:
            logger.info("Shutting down monitoring scheduler")
            self.scheduler.shutdown(wait=False)
            self._started = False

    def sync_all_jobs(self, db: Session) -> None:
        active_apis = db.query(models.MonitoredAPI).filter(models.MonitoredAPI.is_active.is_(True)).all()
        active_ids = {api.id for api in active_apis}

        for job in list(self.scheduler.get_jobs()):
            if job.id.startswith("monitor-api-"):
                api_id = int(job.id.replace("monitor-api-", ""))
                if api_id not in active_ids:
                    self.scheduler.remove_job(job.id)

        for api in active_apis:
            self.schedule_api(api)

        logger.info("Synced monitoring jobs", extra={"active_job_count": len(active_apis)})

    def schedule_api(self, api: models.MonitoredAPI) -> None:
        if self.scheduler.get_job(f"monitor-api-{api.id}"):
            self.scheduler.remove_job(f"monitor-api-{api.id}")

        if not api.is_active:
            return

        self.scheduler.add_job(
            func=self._check_api_job,
            trigger="interval",
            seconds=max(10, int(api.monitoring_interval or 60)),
            id=f"monitor-api-{api.id}",
            kwargs={"api_id": api.id},
            replace_existing=True,
        )

        logger.info("Scheduled monitored API", extra={"api_id": api.id, "interval_seconds": api.monitoring_interval})

    def remove_api(self, api_id: int) -> None:
        job_id = f"monitor-api-{api_id}"
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)
            logger.info("Removed monitoring job", extra={"api_id": api_id})

    def check_api_now(self, api_id: int) -> None:
        self._check_api_job(api_id=api_id)

    def _check_api_job(self, api_id: int) -> None:
        from app.db.session import SessionLocal

        db = SessionLocal()
        try:
            api = db.query(models.MonitoredAPI).filter(models.MonitoredAPI.id == api_id).first()
            if not api or not api.is_active:
                return

            result = self._perform_request(api)
            self._update_health_state(db, api, result)
            log = models.MonitoringLog(
                api_id=api.id,
                status_code=result["status_code"],
                success=result["success"],
                response_time=result["response_time"],
                error_message=result["error_message"],
                checked_at=datetime.utcnow(),
            )
            db.add(log)
            db.commit()
            logger.info(
                "Completed monitoring check",
                extra={"api_id": api.id, "success": result["success"], "status_code": result["status_code"]},
            )
        except Exception:
            logger.exception("Monitoring check failed unexpectedly", extra={"api_id": api_id})
        finally:
            db.close()

    def _categorize_failure(self, error_message: str | None) -> str:
        if not error_message:
            return "unknown_error"
        lowered = error_message.lower()
        if "timeout" in lowered:
            return "timeout"
        if "name or service not known" in lowered or "dns" in lowered:
            return "dns_error"
        if "connection" in lowered:
            return "connection_error"
        return "request_error"

    def _health_state_for_failures(self, consecutive_failures: int, success: bool) -> str:
        if success:
            return "healthy"
        if consecutive_failures >= 3:
            return "critical"
        if consecutive_failures == 2:
            return "warning"
        return "warning"

    def _update_health_state(self, db: Session, api: models.MonitoredAPI, result: dict) -> None:
        previous_failure_count = int(api.consecutive_failures or 0)
        if result["success"]:
            api.consecutive_failures = 0
        else:
            api.consecutive_failures = previous_failure_count + 1

        api.last_status_code = result["status_code"]
        api.last_response_time = result["response_time"]
        api.last_error_message = result["error_message"]
        api.last_checked_at = datetime.utcnow()
        api.health_state = self._health_state_for_failures(api.consecutive_failures, result["success"])
        db.add(api)
        db.commit()

        if not result["success"]:
            failure_type = self._categorize_failure(result["error_message"])
            if previous_failure_count == 0:
                NotificationService.create_notification(
                    db=db,
                    user_id=api.owner_id,
                    api_id=api.id,
                    title=f"{api.name} check failed",
                    message=f"{api.name} reported a {failure_type.replace('_', ' ')} while monitoring.",
                    severity="warning",
                )
            elif api.consecutive_failures == 2:
                NotificationService.create_notification(
                    db=db,
                    user_id=api.owner_id,
                    api_id=api.id,
                    title=f"{api.name} has consecutive failures",
                    message=f"{api.name} has failed {api.consecutive_failures} times in a row.",
                    severity="warning",
                )
            elif api.consecutive_failures >= 3:
                NotificationService.create_notification(
                    db=db,
                    user_id=api.owner_id,
                    api_id=api.id,
                    title=f"{api.name} is critical",
                    message=f"{api.name} has failed {api.consecutive_failures} times in a row and needs attention.",
                    severity="critical",
                )

    def _perform_request(self, api: models.MonitoredAPI) -> dict:
        attempts = 2
        last_error = None
        for _ in range(attempts):
            start = datetime.utcnow()
            try:
                with httpx.Client(timeout=10.0, follow_redirects=True) as client:
                    response = client.request((api.request_method or "GET").upper(), api.url)
                response_time = (datetime.utcnow() - start).total_seconds() * 1000
                expected_status_code = int(api.expected_status_code or 200)
                success = response.status_code == expected_status_code
                return {
                    "status_code": response.status_code,
                    "success": success,
                    "response_time": round(response_time, 2),
                    "error_message": None if success else f"Expected HTTP {expected_status_code} but received {response.status_code}",
                }
            except httpx.TimeoutException:
                last_error = "timeout"
            except httpx.RequestError as exc:
                last_error = str(exc)
            except Exception as exc:
                last_error = str(exc)
                logger.exception("Unexpected monitoring request exception", extra={"api_id": api.id})

        elapsed = 0.0
        return {
            "status_code": None,
            "success": False,
            "response_time": elapsed,
            "error_message": last_error or "Monitoring request failed",
        }


monitoring_service = MonitoringService()
