from __future__ import annotations

import os
from dataclasses import dataclass

MAX_SCAN_MESSAGES = 1000
MAX_FETCHED_PROXIES = 1000
DEFAULT_API_ID = 2040
DEFAULT_API_HASH = "b18441a1ff607e10a989891a5462e627"


@dataclass
class Config:
    """
    Только инфраструктура и тюнинг. Параметры запуска (сколько прокси найти,
    временное окно) выбираются интерактивно в UI.
    """
    api_id: int = DEFAULT_API_ID
    api_hash: str = DEFAULT_API_HASH
    tcp_timeout: float = 5.0
    proxy_check_concurrency: int = 8
    # Ограничение на кол-во сообщений канала за один запуск парсинга.
    max_scan_messages: int = MAX_SCAN_MESSAGES
    channel: str = "ProxyMTProto"
    candidates_file: str = "proxies.json"
    auto_add_to_telegram: bool = False

    def __post_init__(self) -> None:
        if self.proxy_check_concurrency < 1:
            raise ValueError("PROXY_CHECK_CONCURRENCY должно быть не меньше 1.")
        self.max_scan_messages = max(1, min(self.max_scan_messages, MAX_SCAN_MESSAGES))

    @staticmethod
    def from_env() -> Config:
        return Config(
            tcp_timeout=float(os.environ.get("TCP_TIMEOUT", "15")),
            proxy_check_concurrency=int(os.environ.get("PROXY_CHECK_CONCURRENCY", "8")),
            max_scan_messages=int(os.environ.get("MAX_SCAN_MESSAGES", str(MAX_SCAN_MESSAGES))),
            auto_add_to_telegram=os.environ.get("AUTO_ADD_TO_TELEGRAM", "").lower() in ("1", "true", "yes"),
        )
