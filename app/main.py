from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.application.notification_use_case import NotificationUseCase
from app.core.config import get_settings
from app.domain.notification import NotificationChannel
from app.infrastructure.api.routes import router as api_router
from app.infrastructure.channels.email_sender import EmailNotificationSender
from app.infrastructure.channels.sms_sender import SmsNotificationSender
from app.infrastructure.channels.whatsapp_sender import WhatsAppNotificationSender
from app.infrastructure.db.firebase_client import init_firebase
from app.infrastructure.discovery.eureka_client import EurekaClient
from app.infrastructure.repositories.notification_repository import NotificationRepository


def create_app() -> FastAPI:
    settings = get_settings()

    senders = {
        NotificationChannel.EMAIL: EmailNotificationSender(settings),
        NotificationChannel.SMS: SmsNotificationSender(settings),
        NotificationChannel.WHATSAPP: WhatsAppNotificationSender(settings),
    }
    repository = NotificationRepository(settings)
    use_case = NotificationUseCase(senders=senders, repository=repository)
    eureka_client = EurekaClient(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_firebase(settings)
        eureka_client.start()
        try:
            yield
        finally:
            eureka_client.stop()

    app = FastAPI(
        title="CampusConnect Notification Service",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.notification_use_case = use_case
    app.include_router(api_router)
    return app


app = create_app()