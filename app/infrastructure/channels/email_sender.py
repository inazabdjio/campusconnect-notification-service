from email.message import EmailMessage
import smtplib

from app.core.config import Settings
from app.domain.notification import NotificationChannel, NotificationStatus
from app.infrastructure.channels.base_sender import BaseNotificationSender


class EmailNotificationSender(BaseNotificationSender):
    channel = NotificationChannel.EMAIL

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def send(self, recipient: str, subject: str, plain_text: str, html_body: str) -> tuple[NotificationStatus, str]:
        if not self.settings.email_enabled:
            return NotificationStatus.NOT_CONFIGURED, "Canal EMAIL désactivé dans la configuration."
        if not self.settings.smtp_host or not self.settings.smtp_username or not self.settings.smtp_password:
            return NotificationStatus.NOT_CONFIGURED, "Paramètres SMTP incomplets (SMTP_HOST/USERNAME/PASSWORD)."

        from_email = (getattr(self.settings, "smtp_from_email", "") or self.settings.smtp_username).strip()

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = f"{self.settings.smtp_sender_name} <{from_email}>"
        msg["To"] = recipient
        msg.set_content(plain_text)
        msg.add_alternative(html_body, subtype="html")

        try:
            with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port, timeout=15) as server:
                if self.settings.smtp_use_tls:
                    server.starttls()
                server.login(self.settings.smtp_username, self.settings.smtp_password)
                server.send_message(msg)
            return NotificationStatus.SENT, f"E-mail envoyé avec succès via {self.settings.smtp_host}."
        except Exception as exc:
            return NotificationStatus.FAILED, f"Erreur envoi e-mail : {exc}"