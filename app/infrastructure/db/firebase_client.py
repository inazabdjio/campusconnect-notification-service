import firebase_admin
from firebase_admin import credentials, db

from app.core.config import Settings, parse_firebase_credentials_dict


def init_firebase(settings: Settings) -> bool:
    if not settings.firebase_database_url:
        return False

    if firebase_admin._apps:
        return True

    cred_dict = parse_firebase_credentials_dict(settings)
    if not cred_dict:
        return False

    cred = credentials.Certificate(cred_dict)
    firebase_admin.initialize_app(cred, {"databaseURL": settings.firebase_database_url})
    return True


def get_notifications_ref(settings: Settings):
    if not init_firebase(settings):
        return None
    root = settings.firebase_root_path.strip("/") or "notifications"
    return db.reference(root)