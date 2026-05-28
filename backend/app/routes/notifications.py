from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.dependencies.auth import get_current_user
from app.schemas.notification import NotificationOut
from app.services.notifications import NotificationService

router = APIRouter()


@router.get("/", response_model=list[NotificationOut])
def list_notifications(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return NotificationService.list_notifications(db, current_user.id)


@router.get("/unread-count")
def unread_count(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return {"count": NotificationService.unread_count(db, current_user.id)}


@router.patch("/{notification_id}/read", response_model=NotificationOut)
def mark_notification_read(notification_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    notification = NotificationService.mark_as_read(db, notification_id, current_user.id)
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return notification


@router.patch("/read-all")
def mark_all_read(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    count = NotificationService.mark_all_as_read(db, current_user.id)
    return {"marked": count}


@router.delete("/")
def clear_notifications(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    count = NotificationService.clear_notifications(db, current_user.id)
    return {"deleted": count}
