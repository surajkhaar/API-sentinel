"""Notification system with pluggable adapters."""

from app.notifications.adapters import (
    NotificationAdapter,
    EmailAdapter,
    SlackAdapter,
    DashboardAdapter,
    NotificationAdapterFactory,
)

__all__ = [
    "NotificationAdapter",
    "EmailAdapter",
    "SlackAdapter",
    "DashboardAdapter",
    "NotificationAdapterFactory",
]
