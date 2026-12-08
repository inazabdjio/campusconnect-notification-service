from app.domain.notification import (
    NotificationChannel,
    NotificationRecord,
    NotificationRequest,
)
from app.infrastructure.channels.base_sender import BaseNotificationSender
from app.infrastructure.repositories.notification_repository import NotificationRepository
from app.templates.notification_templates import build_notification_content


class NotificationUseCase:
    def __init__(
        self,
        senders: dict[NotificationChannel, BaseNotificationSender],
        repository: NotificationRepository,
    ) -> None:
        self.senders = senders
        self.repository = repository

    def send_notification(self, req: NotificationRequest) -> NotificationRecord:
        # Un seul canal est sélectionné et exécuté
        sender = self.senders[req.channel]
        subject, plain_text, html_body = build_notification_content(req)
        status, detail = sender.send(
            recipient=req.recipient,
            subject=subject,
            plain_text=plain_text,
            html_body=html_body,
        )

        record = NotificationRecord(
            channel=req.channel,
            recipient=req.recipient,
            recipient_name=req.recipient_name,
            event_type=req.event_type,
            subject=subject,
            body=plain_text,
            status=status,
            detail=detail,
        )
        return self.repository.save(record)

    def list_notifications(self, limit: int = 50) -> list[dict]:
        return self.repository.list_recent(limit=limit)

    def get_notification(self, notification_id: str) -> dict | None:
        return self.repository.get_by_id(notification_id)