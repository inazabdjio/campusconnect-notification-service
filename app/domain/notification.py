from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, field_validator


class NotificationChannel(str, Enum):
    EMAIL = "EMAIL"
    SMS = "SMS"
    WHATSAPP = "WHATSAPP"


class NotificationStatus(str, Enum):
    SENT = "SENT"
    FAILED = "FAILED"
    NOT_CONFIGURED = "NOT_CONFIGURED"


class NotificationRequest(BaseModel):
    # Canal unique obligatoire choisi par l'utilisateur (EMAIL, SMS ou WHATSAPP)
    channel: NotificationChannel
    recipient: str = Field(..., min_length=3, max_length=255)
    recipient_name: str = Field(default="Étudiant(e)", min_length=1, max_length=120)
    event_type: str = Field(default="GENERAL", min_length=1, max_length=80)
    subject: str | None = Field(default=None, max_length=180)
    message: str | None = Field(default=None, max_length=2000)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("recipient")
    @classmethod
    def validate_recipient(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Le destinataire ne peut pas être vide.")
        return cleaned


class NotificationRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    channel: NotificationChannel
    recipient: str
    recipient_name: str
    event_type: str
    subject: str
    body: str
    status: NotificationStatus
    detail: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())