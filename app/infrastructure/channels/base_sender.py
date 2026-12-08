from abc import ABC, abstractmethod
from app.domain.notification import NotificationChannel, NotificationStatus


class BaseNotificationSender(ABC):
    channel: NotificationChannel

    @abstractmethod
    def send(self, recipient: str, subject: str, plain_text: str, html_body: str) -> tuple[NotificationStatus, str]:
        """
        Envoie une notification et retourne (NotificationStatus, message_detail).
        """
        raise NotImplementedError