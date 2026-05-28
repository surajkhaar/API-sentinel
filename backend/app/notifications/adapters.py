"""Notification adapter factory and built-in adapters."""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from app.services.logging import get_logger

logger = get_logger(__name__)


class NotificationAdapter(ABC):
    """Abstract base class for notification providers."""
    
    @abstractmethod
    def send(self, recipient: str, subject: str, message: str, **kwargs) -> bool:
        """
        Send a notification.
        
        Args:
            recipient: Email address or webhook URL
            subject: Notification subject
            message: Notification body
            **kwargs: Additional provider-specific parameters
            
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def is_configured(self) -> bool:
        """Check if adapter is properly configured."""
        pass


class EmailAdapter(NotificationAdapter):
    """Email notification adapter using SMTP."""
    
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        username: str,
        password: str,
        from_address: str,
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_address = from_address
    
    def send(self, recipient: str, subject: str, message: str, **kwargs) -> bool:
        """
        Send email via SMTP.
        
        This is a stub implementation. In production, integrate with:
        - smtplib for direct SMTP
        - SendGrid API
        - AWS SES
        - Mailgun
        """
        try:
            logger.info(
                f"Email notification sent",
                extra={
                    "provider": "smtp",
                    "recipient": recipient,
                    "subject": subject,
                }
            )
            # TODO: Implement actual SMTP sending
            # import smtplib
            # from email.mime.text import MIMEText
            # msg = MIMEText(message)
            # msg["Subject"] = subject
            # msg["From"] = self.from_address
            # msg["To"] = recipient
            # with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            #     server.starttls()
            #     server.login(self.username, self.password)
            #     server.send_message(msg)
            return True
        except Exception as e:
            logger.error(f"Email notification failed: {e}", exc_info=True)
            return False
    
    def is_configured(self) -> bool:
        """Check if SMTP is properly configured."""
        return bool(
            self.smtp_host
            and self.smtp_port
            and self.username
            and self.password
            and self.from_address
        )


class SlackAdapter(NotificationAdapter):
    """Slack webhook notification adapter."""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def send(self, recipient: str, subject: str, message: str, **kwargs) -> bool:
        """
        Send notification to Slack via webhook.
        
        This is a stub implementation. In production, use:
        - requests library to POST to webhook
        - slack-sdk for more advanced features
        """
        try:
            logger.info(
                f"Slack notification sent",
                extra={
                    "provider": "slack",
                    "subject": subject,
                }
            )
            # TODO: Implement actual Slack webhook
            # import requests
            # payload = {
            #     "text": f"*{subject}*\n{message}",
            #     "channel": recipient or "#alerts",
            # }
            # response = requests.post(self.webhook_url, json=payload, timeout=5)
            # response.raise_for_status()
            return True
        except Exception as e:
            logger.error(f"Slack notification failed: {e}", exc_info=True)
            return False
    
    def is_configured(self) -> bool:
        """Check if Slack webhook is properly configured."""
        return bool(self.webhook_url and self.webhook_url.startswith("https://"))


class DashboardAdapter(NotificationAdapter):
    """Dashboard-only adapter (default, always enabled)."""
    
    def send(self, recipient: str, subject: str, message: str, **kwargs) -> bool:
        """
        Notification is already stored in database via NotificationService.
        This adapter just logs it.
        """
        logger.info(
            f"Dashboard notification",
            extra={
                "provider": "dashboard",
                "subject": subject,
                "recipient": recipient,
            }
        )
        return True
    
    def is_configured(self) -> bool:
        """Dashboard adapter is always configured."""
        return True


class NotificationAdapterFactory:
    """Factory for creating and managing notification adapters."""
    
    @staticmethod
    def create_email_adapter(
        smtp_host: str,
        smtp_port: int,
        username: str,
        password: str,
        from_address: str,
    ) -> Optional[EmailAdapter]:
        """Create email adapter if all credentials are provided."""
        if not all([smtp_host, smtp_port, username, password, from_address]):
            logger.debug("Email adapter not configured (missing credentials)")
            return None
        return EmailAdapter(smtp_host, smtp_port, username, password, from_address)
    
    @staticmethod
    def create_slack_adapter(webhook_url: str) -> Optional[SlackAdapter]:
        """Create Slack adapter if webhook URL is provided."""
        if not webhook_url or not webhook_url.startswith("https://"):
            logger.debug("Slack adapter not configured (invalid or missing webhook URL)")
            return None
        return SlackAdapter(webhook_url)
    
    @staticmethod
    def create_dashboard_adapter() -> DashboardAdapter:
        """Create dashboard adapter (always available)."""
        return DashboardAdapter()
