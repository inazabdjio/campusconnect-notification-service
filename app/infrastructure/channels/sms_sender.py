from app.core.config import Settings
from app.domain.notification import NotificationChannel, NotificationStatus
from app.infrastructure.channels.base_sender import BaseNotificationSender


class SmsNotificationSender(BaseNotificationSender):
    """
    [EXTENSION FUTURE - CANAL SMS]
    Pour ajouter l'envoi SMS réel plus tard sans modifier le reste du projet :
    1. Renseigne SMS_ENABLED=true, SMS_PROVIDER_URL, SMS_API_KEY, SMS_SENDER_ID dans .env / config.py.
    2. Implémente l'appel HTTP vers ton fournisseur SMS dans la méthode `send(...)` ci-dessous.
    3. Retourne NotificationStatus.SENT si OK ou NotificationStatus.FAILED en cas d'erreur.
    """

    channel = NotificationChannel.SMS

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, recipient: str, subject: str, plain_text: str, html_body: str) -> tuple[NotificationStatus, str]:
        if not self.settings.sms_enabled or not self.settings.sms_provider_url:
            return (
                NotificationStatus.NOT_CONFIGURED,
                "Canal SMS non encore activé. Ajoute ton fournisseur dans app/infrastructure/channels/sms_sender.py.",
            )

        # TODO (futur) : effectuer l'appel HTTP POST vers self.settings.sms_provider_url avec self.settings.sms_api_key
        return (
            NotificationStatus.NOT_CONFIGURED,
            "Code fournisseur SMS à brancher dans app/infrastructure/channels/sms_sender.py.",
        )