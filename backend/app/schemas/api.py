from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class MonitoredAPICreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    url: HttpUrl
    request_method: Optional[str] = Field(default="GET", max_length=12)
    expected_status_code: Optional[int] = Field(default=200, ge=100, le=599)
    monitoring_interval: Optional[int] = Field(default=60, ge=10, le=86400)
    is_active: Optional[bool] = True


class MonitoredAPIUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    url: Optional[HttpUrl] = None
    request_method: Optional[str] = Field(default=None, max_length=12)
    expected_status_code: Optional[int] = Field(default=None, ge=100, le=599)
    monitoring_interval: Optional[int] = Field(default=None, ge=10, le=86400)
    is_active: Optional[bool] = None


class MonitoredAPIOut(BaseModel):
    id: int
    owner_id: int
    name: str
    url: str
    request_method: str
    expected_status_code: int
    monitoring_interval: int
    is_active: bool
    health_state: str
    consecutive_failures: int
    last_status_code: Optional[int] = None
    last_response_time: Optional[float] = None
    last_error_message: Optional[str] = None
    last_checked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    latest_status_code: Optional[int] = None
    latest_response_time: Optional[float] = None
    latest_checked_at: Optional[datetime] = None
    latest_success: Optional[bool] = None
    latest_error_message: Optional[str] = None

    class Config:
        from_attributes = True


class MonitoringLogOut(BaseModel):
    id: int
    api_id: int
    status_code: Optional[int]
    success: bool
    response_time: Optional[float]
    error_message: Optional[str]
    checked_at: datetime

    class Config:
        from_attributes = True


class DashboardAnalyticsOut(BaseModel):
    total_monitored_apis: int
    active_apis: int
    failed_apis: int
    average_response_time: float
    uptime_percentage: float


class MonitoringTrendsOut(BaseModel):
    labels: list[str]
    response_times: list[float]
    failures: list[int]
    uptime: list[float]


