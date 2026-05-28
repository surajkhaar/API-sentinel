from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.api import MonitoredAPICreate, MonitoredAPIOut, MonitoredAPIUpdate
from app.services.apis import MonitoredAPIService

router = APIRouter()


@router.get("/", response_model=list[MonitoredAPIOut])
def list_apis(
    search: Optional[str] = None,
    status: Optional[str] = None,
    is_active: Optional[bool] = None,
    sort_by: str = Query(default="created_at", pattern="^(created_at|response_time|failures|status)$"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return MonitoredAPIService.search_owned_apis(
        db=db,
        user_id=current_user.id,
        search=search,
        status=status,
        is_active=is_active,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.post("/", response_model=MonitoredAPIOut, status_code=201)
def create_api(payload: MonitoredAPICreate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return MonitoredAPIService.create_api(db, current_user.id, payload)


@router.get("/{api_id}", response_model=MonitoredAPIOut)
def get_api(api_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return MonitoredAPIService.get_owned_api(db, api_id, current_user.id)


@router.put("/{api_id}", response_model=MonitoredAPIOut)
def update_api(api_id: int, payload: MonitoredAPIUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return MonitoredAPIService.update_api(db, api_id, current_user.id, payload)


@router.patch("/{api_id}/toggle", response_model=MonitoredAPIOut)
def toggle_api(api_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return MonitoredAPIService.toggle_api_status(db, api_id, current_user.id)


@router.delete("/{api_id}")
def delete_api(api_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return MonitoredAPIService.delete_api(db, api_id, current_user.id)

