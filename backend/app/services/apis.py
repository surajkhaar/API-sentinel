from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, selectinload

from app import models
from app.schemas.api import MonitoredAPICreate, MonitoredAPIUpdate
from app.services.monitoring import monitoring_service


class MonitoredAPIService:
    @staticmethod
    def _get_owned_api(db: Session, api_id: int, user_id: int) -> models.MonitoredAPI:
        api = (
            db.query(models.MonitoredAPI)
            .filter(models.MonitoredAPI.id == api_id, models.MonitoredAPI.owner_id == user_id)
            .first()
        )
        if not api:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API not found")
        return api

    @staticmethod
    def _attach_latest_log_fields(api: models.MonitoredAPI) -> models.MonitoredAPI:
        latest_log = max(api.logs, key=lambda log: log.checked_at, default=None)
        api.latest_status_code = latest_log.status_code if latest_log else None
        api.latest_response_time = latest_log.response_time if latest_log else None
        api.latest_checked_at = latest_log.checked_at if latest_log else None
        api.latest_success = latest_log.success if latest_log else None
        api.latest_error_message = latest_log.error_message if latest_log else None
        api.health_state = api.health_state or MonitoredAPIService._derive_status(api)
        return api

    @staticmethod
    def _derive_status(api: models.MonitoredAPI) -> str:
        if not api.is_active:
            return "inactive"
        if api.consecutive_failures >= 3:
            return "critical"
        if api.consecutive_failures >= 1:
            return "warning"
        return "healthy"

    @classmethod
    def list_owned_apis(cls, db: Session, user_id: int):
        apis = (
            db.query(models.MonitoredAPI)
            .options(selectinload(models.MonitoredAPI.logs))
            .filter(models.MonitoredAPI.owner_id == user_id)
            .order_by(models.MonitoredAPI.created_at.desc())
            .all()
        )
        return [cls._attach_latest_log_fields(api) for api in apis]

    @classmethod
    def get_owned_api(cls, db: Session, api_id: int, user_id: int):
        api = cls._get_owned_api(db, api_id, user_id)
        return cls._attach_latest_log_fields(api)

    @classmethod
    def search_owned_apis(
        cls,
        db: Session,
        user_id: int,
        search: Optional[str] = None,
        status: Optional[str] = None,
        is_active: Optional[bool] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ):
        apis = cls.list_owned_apis(db, user_id)

        if search:
            term = search.lower()
            apis = [api for api in apis if term in api.name.lower() or term in api.url.lower()]

        if is_active is not None:
            apis = [api for api in apis if api.is_active is is_active]

        if status:
            apis = [api for api in apis if cls._derive_status(api) == status]

        reverse = sort_order.lower() != "asc"
        if sort_by == "response_time":
            apis = sorted(apis, key=lambda api: api.latest_response_time or 0, reverse=reverse)
        elif sort_by == "failures":
            apis = sorted(apis, key=lambda api: api.consecutive_failures or 0, reverse=reverse)
        elif sort_by == "status":
            health_rank = {"critical": 3, "warning": 2, "healthy": 1, "inactive": 0}
            apis = sorted(apis, key=lambda api: health_rank.get(cls._derive_status(api), 0), reverse=reverse)
        else:
            apis = sorted(apis, key=lambda api: api.created_at, reverse=reverse)

        return apis

    @classmethod
    def create_api(cls, db: Session, user_id: int, payload: MonitoredAPICreate):
        api = models.MonitoredAPI(
            owner_id=user_id,
            name=payload.name,
            url=str(payload.url),
            request_method=(payload.request_method or "GET").upper(),
            expected_status_code=int(payload.expected_status_code or 200),
            monitoring_interval=payload.monitoring_interval or 60,
            is_active=bool(payload.is_active),
        )
        db.add(api)
        db.commit()
        db.refresh(api)
        monitoring_service.schedule_api(api)
        if api.is_active:
            monitoring_service.check_api_now(api.id)
        return cls._attach_latest_log_fields(api)

    @classmethod
    def update_api(cls, db: Session, api_id: int, user_id: int, payload: MonitoredAPIUpdate):
        api = cls._get_owned_api(db, api_id, user_id)
        changes = payload.dict(exclude_unset=True)
        for key, value in changes.items():
            if key == "url" and value is not None:
                setattr(api, key, str(value))
            elif key == "request_method" and value is not None:
                setattr(api, key, value.upper())
            elif key == "expected_status_code" and value is not None:
                setattr(api, key, int(value))
            elif value is not None:
                setattr(api, key, value)

        db.add(api)
        db.commit()
        db.refresh(api)
        if api.is_active:
            monitoring_service.schedule_api(api)
            monitoring_service.check_api_now(api.id)
        else:
            monitoring_service.remove_api(api.id)
        return cls._attach_latest_log_fields(api)

    @classmethod
    def delete_api(cls, db: Session, api_id: int, user_id: int):
        api = cls._get_owned_api(db, api_id, user_id)
        monitoring_service.remove_api(api.id)
        db.delete(api)
        db.commit()
        return {"ok": True}

    @classmethod
    def toggle_api_status(cls, db: Session, api_id: int, user_id: int):
        api = cls._get_owned_api(db, api_id, user_id)
        api.is_active = not api.is_active
        db.add(api)
        db.commit()
        db.refresh(api)
        if api.is_active:
            monitoring_service.schedule_api(api)
            monitoring_service.check_api_now(api.id)
        else:
            monitoring_service.remove_api(api.id)
        return cls._attach_latest_log_fields(api)
