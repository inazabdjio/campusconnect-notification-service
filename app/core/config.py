from functools import lru_cache
import json
import os
from typing import Any

import httpx
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "campusconnect-notification-service"
    eureka_app_name: str = "NOTIFICATION-SERVICE"
    service_port: int = 8006
    host_name: str = "localhost"
    use_https: bool = False

    eureka_enabled: bool = False
    eureka_server_url: str = "http://localhost:8761/eureka"
    config_server_url: str = ""
    config_profile: str = "dev"

    firebase_database_url: str = ""
    firebase_credentials_path: str = "./serviceAccountKey.json"
    firebase_credentials_json: str = ""
    firebase_root_path: str = "notifications"

    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_sender_name: str = "CampusConnect"
    smtp_use_tls: bool = True
    email_enabled: bool = True

    # Emplacement prévu pour activer et configurer SMS et WhatsApp plus tard
    sms_enabled: bool = False
    sms_provider_url: str = ""
    sms_api_key: str = ""
    sms_sender_id: str = "CampusConnect"

    whatsapp_enabled: bool = False
    whatsapp_api_url: str = ""
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


def _fetch_remote_config(config_server_url: str, app_name: str, profile: str) -> dict[str, Any]:
    if not config_server_url:
        return {}
    url = f"{config_server_url.rstrip('/')}/{app_name}/{profile}"
    try:
        with httpx.Client(timeout=3.0) as client:
            resp = client.get(url)
            resp.raise_for_status()
            data = resp.json()
        merged: dict[str, Any] = {}
        for source in reversed(data.get("propertySources", [])):
            props = source.get("source", {})
            if isinstance(props, dict):
                merged.update(props)
        return merged
    except Exception:
        return {}


@lru_cache
def get_settings() -> Settings:
    base = Settings()
    remote = _fetch_remote_config(base.config_server_url, base.app_name, base.config_profile)
    if not remote:
        return base

    updates: dict[str, Any] = {}
    mapping = {
        "server.port": ("SERVICE_PORT", "service_port", int),
        "eureka.client.service-url.defaultZone": ("EUREKA_SERVER_URL", "eureka_server_url", str),
        "firebase.database-url": ("FIREBASE_DATABASE_URL", "firebase_database_url", str),
    }
    for prop_key, (env_key, field_name, caster) in mapping.items():
        if prop_key in remote and env_key not in os.environ:
            try:
                updates[field_name] = caster(remote[prop_key])
            except (ValueError, TypeError):
                pass

    return base.model_copy(update=updates) if updates else base


def parse_firebase_credentials_dict(settings: Settings) -> dict[str, Any] | None:
    if settings.firebase_credentials_json.strip():
        return json.loads(settings.firebase_credentials_json)
    if settings.firebase_credentials_path and os.path.exists(settings.firebase_credentials_path):
        with open(settings.firebase_credentials_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None