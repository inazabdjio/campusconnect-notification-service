import pytest
from fastapi.testclient import TestClient

from app.application.notification_use_case import NotificationUseCase
from app.core.config import Settings
from app.domain.notification import NotificationChannel, NotificationStatus
from app.infrastructure.channels.base_sender import BaseNotificationSender
from app.infrastructure.channels.sms_sender import SmsNotificationSender
from app.infrastructure.channels.whatsapp_sender import WhatsAppNotificationSender
from app.infrastructure.repositories.notification_repository import NotificationRepository
from app.main import create_app


class FakeEmailSender(BaseNotificationSender):
    channel = NotificationChannel.EMAIL

    def send(self, recipient: str, subject: str, plain_text: str, html_body: str):
        return NotificationStatus.SENT, f"Simulé OK vers {recipient}"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr("app.main.init_firebase", lambda settings: False)
    monkeypatch.setattr("app.main.EurekaClient.start", lambda self: None)
    monkeypatch.setattr("app.main.EurekaClient.stop", lambda self: None)

    app = create_app()
    settings = Settings(email_enabled=True, sms_enabled=False, whatsapp_enabled=False)
    repo = NotificationRepository(settings)
    use_case = NotificationUseCase(
        senders={
            NotificationChannel.EMAIL: FakeEmailSender(),
            NotificationChannel.SMS: SmsNotificationSender(settings),
            NotificationChannel.WHATSAPP: WhatsAppNotificationSender(settings),
        },
        repository=repo,
    )
    app.state.notification_use_case = use_case
    return TestClient(app)