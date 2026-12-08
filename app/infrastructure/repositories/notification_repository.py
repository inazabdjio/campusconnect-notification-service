from app.core.config import Settings
from app.domain.notification import NotificationRecord
from app.infrastructure.db.firebase_client import get_notifications_ref


class NotificationRepository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        # Repli mémoire uniquement si Firebase n'est pas configuré (ex. tests unitaires isolés)
        self._memory_store: dict[str, dict] = {}

    def save(self, record: NotificationRecord) -> NotificationRecord:
        payload = record.model_dump(mode="json")
        ref = get_notifications_ref(self.settings)
        if ref is not None:
            ref.child(record.id).set(payload)
        else:
            self._memory_store[record.id] = payload
        return record

    def list_recent(self, limit: int = 50) -> list[dict]:
        ref = get_notifications_ref(self.settings)
        if ref is not None:
            raw = ref.order_by_key().limit_to_last(limit).get()
            if not isinstance(raw, dict):
                return []
            items = list(raw.values())
            items.reverse()
            return items

        items = list(self._memory_store.values())
        items.reverse()
        return items[:limit]

    def get_by_id(self, notification_id: str) -> dict | None:
        ref = get_notifications_ref(self.settings)
        if ref is not None:
            val = ref.child(notification_id).get()
            return val if isinstance(val, dict) else None
        return self._memory_store.get(notification_id)