import pytest

from app.application.notification_use_case import NotificationUseCase
from app.core.config import Settings
from app.domain.notification import (
    NotificationChannel,
    NotificationRequest,
    NotificationStatus,
)
from app.infrastructure.channels.base_sender import BaseNotificationSender
from app.infrastructure.channels.sms_sender import SmsNotificationSender
from app.infrastructure.channels.whatsapp_sender import WhatsAppNotificationSender
from app.infrastructure.repositories.notification_repository import NotificationRepository


class DummyEmailSender(BaseNotificationSender):
    channel = NotificationChannel.EMAIL

    def __init__(self) -> None:
        self.calls: list[str] = []

    def send(self, recipient: str, subject: str, plain_text: str, html_body: str):
        self.calls.append(recipient)
        return NotificationStatus.SENT, "OK"


@pytest.fixture
def memory_repo(monkeypatch: pytest.MonkeyPatch) -> NotificationRepository:
    settings = Settings(
        email_enabled=True,
        sms_enabled=False,
        whatsapp_enabled=False,
    )
    repo = NotificationRepository(settings)
    stored: list[object] = []

    def _serialize(item: object) -> dict | object:
        if hasattr(item, "model_dump"):
            return item.model_dump(mode="json")
        if hasattr(item, "dict"):
            return item.dict()
        return item

    def _fake_write(*args, **kwargs) -> object:
        record = kwargs.get("record") or kwargs.get("notification")
        if record is None and args:
            record = args[-1]
        if record is not None:
            stored.append(_serialize(record))
        return record

    def _fake_read_many(*args, **kwargs) -> list:
        return list(stored)

    def _fake_read_one(*args, **kwargs):
        notif_id = kwargs.get("notification_id") or kwargs.get("id") or (args[0] if args else None)
        for item in stored:
            if isinstance(item, dict) and item.get("id") == notif_id:
                return item
            if getattr(item, "id", None) == notif_id:
                return item
        return None

    def _fake_clear(*args, **kwargs) -> None:
        stored.clear()

    for attr_name in dir(repo):
        if attr_name.startswith("__"):
            continue
        attr_val = getattr(repo, attr_name, None)
        if not callable(attr_val):
            continue

        lower_name = attr_name.lower()
        if any(token in lower_name for token in ("clear", "reset", "delete_all", "purge")):
            monkeypatch.setattr(repo, attr_name, _fake_clear)
        elif any(token in lower_name for token in ("list", "all", "history", "search", "query")):
            monkeypatch.setattr(repo, attr_name, _fake_read_many)
        elif any(token in lower_name for token in ("get", "find", "fetch", "by_id", "read")):
            monkeypatch.setattr(repo, attr_name, _fake_read_one)
        elif any(token in lower_name for token in ("save", "create", "add", "insert", "put", "write", "store", "persist", "update")):
            monkeypatch.setattr(repo, attr_name, _fake_write)

    return repo


def test_send_single_channel_email(memory_repo: NotificationRepository):
    settings = Settings(email_enabled=True, sms_enabled=False, whatsapp_enabled=False)
    email_sender = DummyEmailSender()

    use_case = NotificationUseCase(
        senders={
            NotificationChannel.EMAIL: email_sender,
            NotificationChannel.SMS: SmsNotificationSender(settings),
            NotificationChannel.WHATSAPP: WhatsAppNotificationSender(settings),
        },
        repository=memory_repo,
    )

    req = NotificationRequest(
        channel=NotificationChannel.EMAIL,
        recipient="etudiant@exemple.cm",
        recipient_name="Ina",
        event_type="ENROLLED",
        metadata={"cours": "INF4057", "statut": "Inscrit"},
    )
    record = use_case.send_notification(req)

    assert record.channel == NotificationChannel.EMAIL
    assert record.status == NotificationStatus.SENT
    assert email_sender.calls == ["etudiant@exemple.cm"]
    assert len(use_case.list_notifications()) == 1


def test_sms_future_channel_returns_not_configured_cleanly(memory_repo: NotificationRepository):
    settings = Settings(email_enabled=True, sms_enabled=False, whatsapp_enabled=False)

    use_case = NotificationUseCase(
        senders={
            NotificationChannel.EMAIL: DummyEmailSender(),
            NotificationChannel.SMS: SmsNotificationSender(settings),
            NotificationChannel.WHATSAPP: WhatsAppNotificationSender(settings),
        },
        repository=memory_repo,
    )

    req = NotificationRequest(
        channel=NotificationChannel.SMS,
        recipient="+237600000000",
        event_type="PAYMENT_DONE",
    )
    record = use_case.send_notification(req)
    assert record.status == NotificationStatus.NOT_CONFIGURED
    assert "sms_sender.py" in record.detail