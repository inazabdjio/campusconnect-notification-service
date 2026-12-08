from app.core.config import Settings
from app.domain.notification import NotificationChannel, NotificationStatus
from app.infrastructure.channels.base_sender import BaseNotificationSender


class WhatsAppNotificationSender(BaseNotificationSender):
    """
    [EXTENSION FUTURE - CANAL WHATSAPP]
    Pour ajouter l'envoi WhatsApp réel plus tard sans modifier le reste du projet :
    1. Renseigne WHATSAPP_ENABLED=true, WHATSAPP_API_URL, WHATSAPP_ACCESS_TOKEN, WHATSAPP_PHONE_NUMBER_ID.
    2. Implémente l'appel HTTP vers ton API WhatsApp dans la méthode `send(...)` ci-dessous.
    3. Retourne NotificationStatus.SENT si OK ou NotificationStatus.FAILED en cas d'erreur.
    """

    channel = NotificationChannel.WHATSAPP

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, recipient: str, subject: str, plain_text: str, html_body: str) -> tuple[NotificationStatus, str]:
        if not self.settings.whatsapp_enabled or not self.settings.whatsapp_api_url:
            return (
                NotificationStatus.NOT_CONFIGURED,
                "Canal WhatsApp non encore activé. Ajoute ton fournisseur dans app/infrastructure/channels/whatsapp_sender.py.",
            )

        # TODO (futur) : effectuer l'appel HTTP POST vers self.settings.whatsapp_api_url avec self.settings.whatsapp_access_token
        return (
            NotificationStatus.NOT_CONFIGURED,
            "Code fournisseur WhatsApp à brancher dans app/infrastructure/channels/whatsapp_sender.py.",
        )