import logging
import socket
import threading
import time

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)


class EurekaClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.enabled = settings.eureka_enabled
        self.eureka_url = settings.eureka_server_url.rstrip("/")
        self.app_name = settings.eureka_app_name.upper()
        self.host_name = settings.host_name
        self.port = 443 if settings.use_https else settings.service_port
        self.use_https = settings.use_https
        self.instance_id = f"{self.host_name}:{self.app_name}:{self.port}"
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def _resolve_ip(self) -> str:
        try:
            return socket.gethostbyname(self.host_name)
        except OSError:
            try:
                return socket.gethostbyname(socket.gethostname())
            except OSError:
                return "127.0.0.1"

    def _instance_payload(self) -> dict:
        scheme = "https" if self.use_https else "http"
        base_url = f"{scheme}://{self.host_name}:{self.port}"
        ip_addr = self._resolve_ip()
        return {
            "instance": {
                "instanceId": self.instance_id,
                "hostName": self.host_name,
                "app": self.app_name,
                "ipAddr": ip_addr,
                "status": "UP",
                "port": {"$": self.port, "@enabled": "true"},
                "vipAddress": self.app_name.lower(),
                "secureVipAddress": self.app_name.lower(),
                "dataCenterInfo": {
                    "@class": "com.netflix.appinfo.InstanceInfo$DefaultDataCenterInfo",
                    "name": "MyOwn",
                },
                "healthCheckUrl": f"{base_url}/health",
                "statusPageUrl": f"{base_url}/health",
                "homePageUrl": f"{base_url}/",
            }
        }

    def register(self) -> None:
        if not self.enabled:
            return
        url = f"{self.eureka_url}/apps/{self.app_name}"
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.post(url, json=self._instance_payload())
                resp.raise_for_status()
        except Exception as exc:
            logger.warning("Enregistrement Eureka impossible pour le moment : %s", exc)

    def heartbeat(self) -> None:
        if not self.enabled:
            return
        url = f"{self.eureka_url}/apps/{self.app_name}/{self.instance_id}"
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.put(url)
                if resp.status_code == 404:
                    self.register()
        except Exception as exc:
            logger.debug("Heartbeat Eureka échoué : %s", exc)

    def _loop(self) -> None:
        self.register()
        while not self._stop_event.wait(30.0):
            self.heartbeat()

    def start(self) -> None:
        if not self.enabled:
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if not self.enabled:
            return
        url = f"{self.eureka_url}/apps/{self.app_name}/{self.instance_id}"
        try:
            with httpx.Client(timeout=3.0) as client:
                client.delete(url)
        except Exception:
            pass