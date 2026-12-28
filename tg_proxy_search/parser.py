from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from telethon.tl.custom import Message

from .models import Proxy


MSK = timezone(timedelta(hours=3))

_PARAM_RE = re.compile(r"([a-z]+)=([^&\s]+)")
_SERVER_RE = re.compile(r"Server:\s*(\S+)", re.IGNORECASE)
_PORT_RE = re.compile(r"Port:\s*(\d+)", re.IGNORECASE)
_SECRET_RE = re.compile(r"Secret:\s*(\S+)", re.IGNORECASE)


def proxy_from_url(url: str, posted_at: str | None = None) -> Proxy | None:
    params: dict[str, str] = dict(_PARAM_RE.findall(url))
    server = params.get("server")
    port_str = params.get("port")
    secret = params.get("secret")
    if not (server and port_str and secret):
        return None
    return _proxy_with_valid_port(server, port_str, secret, posted_at)


def _proxy_with_valid_port(
    server: str, port_str: str, secret: str, posted_at: str | None
) -> Proxy | None:
    try:
        port = int(port_str)
    except ValueError:
        return None
    if not 1 <= port <= 65535:
        return None
    return Proxy(server=server, port=port, secret=secret, posted_at=posted_at)


def extract_from_message(message: Message) -> list[Proxy]:
    # message.date в UTC с таймзоной; конвертируем в МСК для вывода даты публикации.
    date: datetime | None = getattr(message, "date", None)
    posted_at = date.astimezone(MSK).isoformat() if date else None

    # Приоритет: URL из кнопок "Подключиться", уже готовая ссылка tg://proxy
    if message.buttons:
        proxies: list[Proxy] = []
        for row in message.buttons:
            for button in row:
                url: str | None = getattr(button, "url", None)
                if url and "proxy" in url:
                    proxy = proxy_from_url(url, posted_at)
                    if proxy:
                        proxies.append(proxy)
        if proxies:
            return proxies

    # Запасной вариант: текстовый формат "Server: / Port: / Secret:"
    if message.text:
        server_m = _SERVER_RE.search(message.text)
        port_m = _PORT_RE.search(message.text)
        secret_m = _SECRET_RE.search(message.text)
        if server_m and port_m and secret_m:
            proxy = _proxy_with_valid_port(
                server_m.group(1), port_m.group(1), secret_m.group(1), posted_at
            )
            if proxy is not None:
                return [proxy]

    return []
