from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy.orm import Session

from app import models
from app.notifications import NotificationAdapterFactory, NotificationAdapter
from app.services.logging import get_logger

logger = get_logger(__name__)


class NotificationService:
    """Service for managing notifications with multi-adapter support."""
    
    # Class-level adapters cache
    _adapters: Optional[List[NotificationAdapter]] = None
    
    @classmethod
    def _initialize_adapters(cls) -> List[NotificationAdapter]:
        """Initialize notification adapters from configuration."""
        if cls._adapters is not None:
            return cls._adapters
        
        adapters = []
        
        # Always add dashboard adapter
        adapters.append(NotificationAdapterFactory.create_dashboard_adapter())
        
        # Try to add email adapter
        try:
            from app.core.config import (
                EMAIL_ENABLED,
                SMTP_HOST,
                SMTP_PORT,
                SMTP_USERNAME,
                SMTP_PASSWORD,
                EMAIL_FROM_ADDRESS,
            )
            if EMAIL_ENABLED:
                email_adapter = NotificationAdapterFactory.create_email_adapter(
                    SMTP_HOST,
                    SMTP_PORT,
                    SMTP_USERNAME,
                    SMTP_PASSWORD,
                    EMAIL_FROM_ADDRESS,
                )
                if email_adapter:
                    adapters.append(email_adapter)
                    logger.info("Email notification adapter initialized")
                else:
                    logger.warning("Email adapter enabled but not properly configured")
        except Exception as e:
            logger.error(f"Failed to initialize email adapter: {e}")
        
        # Try to add Slack adapter
        try:
            from app.core.config import SLACK_ENABLED, SLACK_WEBHOOK_URL
            if SLACK_ENABLED:
                slack_adapter = NotificationAdapterFactory.create_slack_adapter(SLACK_WEBHOOK_URL)
                if slack_adapter:
                    adapters.append(slack_adapter)
                    logger.info("Slack notification adapter initialized")
                else:
                    logger.warning("Slack adapter enabled but webhook URL not configured")
        except Exception as e:
            logger.error(f"Failed to initialize Slack adapter: {e}")
        
        cls._adapters = adapters
        return adapters
    
    @staticmethod
    def create_notification(
        db: Session,
        user_id: int,
        api_id: int | None,
        title: str,
        message: str,
        severity: str = "warning",
        dedupe_window_minutes: int = 15,
    ) -> models.Notification:
        """Create a notification and send via configured adapters."""
        cooldown_start = datetime.utcnow() - timedelta(minutes=dedupe_window_minutes)
        recent_notification = (
            db.query(models.Notification)
            .filter(
                models.Notification.user_id == user_id,
                models.Notification.api_id == api_id,
                models.Notification.title == title,
                models.Notification.severity == severity,
                models.Notification.created_at >= cooldown_start,
            )
            .order_by(models.Notification.created_at.desc())
            .first()
        )

        if recent_notification:
            return recent_notification

        notification = models.Notification(
            user_id=user_id,
            api_id=api_id,
            title=title,
            message=message,
            severity=severity,
            is_read=False,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        
        # Send via adapters in background (fire and forget)
        try:
            NotificationService.send_via_adapters(user_id, title, message)
        except Exception as e:
            logger.error(f"Failed to send notification via adapters: {e}")
        
        return notification
    
    @staticmethod
    def send_via_adapters(user_id: int, subject: str, message: str) -> bool:
        """Send notification via configured external adapters."""
        adapters = NotificationService._initialize_adapters()
        
        success = False
        for adapter in adapters:
            try:
                # For dashboard, recipient is user_id; for others, use email/webhook
                recipient = str(user_id)  # Can be extended for email/webhook
                if adapter.send(recipient, subject, message):
                    success = True
            except Exception as e:
                logger.error(f"Error sending via adapter {adapter.__class__.__name__}: {e}")
        
        return success
    
    @staticmethod
    def list_notifications(db: Session, user_id: int, limit: int = 50):
        """List notifications for a user."""
        return (
            db.query(models.Notification)
            .filter(models.Notification.user_id == user_id)
            .order_by(models.Notification.created_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def unread_count(db: Session, user_id: int) -> int:
        """Get count of unread notifications for a user."""
        return (
            db.query(models.Notification)
            .filter(models.Notification.user_id == user_id, models.Notification.is_read.is_(False))
            .count()
        )

    @staticmethod
    def mark_as_read(db: Session, notification_id: int, user_id: int):
        """Mark a specific notification as read."""
        notification = (
            db.query(models.Notification)
            .filter(models.Notification.id == notification_id, models.Notification.user_id == user_id)
            .first()
        )
        if not notification:
            return None
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @staticmethod
    def mark_all_as_read(db: Session, user_id: int) -> int:
        """Mark all notifications as read for a user."""
        notifications = (
            db.query(models.Notification)
            .filter(models.Notification.user_id == user_id, models.Notification.is_read.is_(False))
            .all()
        )
        for notification in notifications:
            notification.is_read = True
            notification.read_at = datetime.utcnow()
        db.commit()
        return len(notifications)

    @staticmethod
    def clear_notifications(db: Session, user_id: int) -> int:
        """Delete all notifications for a user."""
        notifications = db.query(models.Notification).filter(models.Notification.user_id == user_id).all()
        count = len(notifications)
        for notification in notifications:
            db.delete(notification)
        db.commit()
        return count
