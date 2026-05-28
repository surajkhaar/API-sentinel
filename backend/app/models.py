from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.session import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    monitored_apis = relationship("MonitoredAPI", back_populates="owner", cascade="all, delete-orphan")


class MonitoredAPI(Base):
    __tablename__ = "monitored_apis"
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), index=True, nullable=False)
    url = Column(String(500), nullable=False, index=True)
    request_method = Column(String(12), default="GET", nullable=False)
    expected_status_code = Column(Integer, default=200, nullable=False)
    monitoring_interval = Column(Integer, default=60, nullable=False)
    is_active = Column(Boolean, default=True)
    health_state = Column(String(16), default="healthy", nullable=False, index=True)
    consecutive_failures = Column(Integer, default=0, nullable=False)
    last_status_code = Column(Integer, nullable=True)
    last_response_time = Column(Float, nullable=True)
    last_error_message = Column(Text, nullable=True)
    last_checked_at = Column(DateTime, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    owner = relationship("User", back_populates="monitored_apis")
    logs = relationship("MonitoringLog", back_populates="api", cascade="all, delete-orphan")


class MonitoringLog(Base):
    __tablename__ = "monitoring_logs"
    id = Column(Integer, primary_key=True, index=True)
    api_id = Column(Integer, ForeignKey("monitored_apis.id", ondelete="CASCADE"), nullable=False, index=True)
    status_code = Column(Integer, nullable=True, index=True)
    success = Column(Boolean, default=False)
    response_time = Column(Float, nullable=True)
    error_message = Column(Text, nullable=True)
    checked_at = Column(DateTime, default=datetime.utcnow, index=True)
    api = relationship("MonitoredAPI", back_populates="logs")


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    api_id = Column(Integer, ForeignKey("monitored_apis.id", ondelete="CASCADE"), nullable=True, index=True)
    title = Column(String(160), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(16), default="warning", nullable=False, index=True)
    is_read = Column(Boolean, default=False, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    read_at = Column(DateTime, nullable=True)


