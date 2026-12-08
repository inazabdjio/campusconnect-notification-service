from fastapi import APIRouter, HTTPException, Query, Request

from app.domain.notification import NotificationRecord, NotificationRequest

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "UP", "service": "campusconnect-notification-service"}


@router.post("/api/notifications/send", response_model=NotificationRecord, status_code=201)
def send_notification(payload: NotificationRequest, request: Request) -> NotificationRecord:
    use_case = request.app.state.notification_use_case
    return use_case.send_notification(payload)


@router.get("/api/notifications")
def list_notifications(request: Request, limit: int = Query(default=50, ge=1, le=200)) -> list[dict]:
    use_case = request.app.state.notification_use_case
    return use_case.list_notifications(limit=limit)


@router.get("/api/notifications/{notification_id}")
def get_notification(notification_id: str, request: Request) -> dict:
    use_case = request.app.state.notification_use_case
    item = use_case.get_notification(notification_id)
    if not item:
        raise HTTPException(status_code=404, detail="Notification introuvable.")
    return item