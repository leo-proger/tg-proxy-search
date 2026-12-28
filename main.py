"""
Интерактивный поиск MTProto-прокси.

Сначала выберите источник: Telegram-канал или список прокси proxies.txt.
Затем выберите, сколько прокси проверить.
"""
from __future__ import annotations

import asyncio
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

import tg_proxy_search as api

load_dotenv()


class C:
    OK   = "\033[32m"
    FAIL = "\033[31m"
    WARN = "\033[33m"
    INFO = "\033[36m"
    DIM  = "\033[2m"
    BOLD = "\033[1m"
    RST  = "\033[0m"


# ── Выбор режима ──────────────────────────────────────────────────────────────

SOURCE_TELEGRAM = 1
SOURCE_PUBLIC_LIST = 2

MODE_FIND_TARGET = 1
MODE_CHECK_ALL = 2
MODE_UPDATE_PUBLIC_LIST = 3
PUBLIC_PROXY_LIST_PATH = Path("proxies.txt")
TELEGRAM_SESSION_FILE = str(Path(__file__).resolve().with_name("telethon.session"))

@dataclass
class RunSettings:
    source: int
    mode: int
    target_working: int | None  # N (режим 1)
    since_hours: float | None   # X (режим 2)


def _ask_int(prompt: str, minimum: int = 1) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if value >= minimum:
                return value
        except ValueError:
            pass
        print(f"{C.FAIL}  Введите целое число ≥ {minimum}.{C.RST}")


def _ask_hours(prompt: str) -> float:
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            value = float(raw)
            if value > 0:
                datetime.now(timezone.utc) - timedelta(hours=value)
                return value
        except (ValueError, OverflowError):
            pass
        print(f"{C.FAIL}  Введите допустимое положительное число часов.{C.RST}")


def _format_last_updated(path: Path) -> str:
    try:
        modified_at = datetime.fromtimestamp(path.stat().st_mtime).astimezone()
    except OSError:
        return "файл отсутствует"
    return modified_at.strftime("%d.%m.%Y %H:%M")


def _progress_bar(current: int, total: int, *, width: int = 24) -> str:
    safe_total = max(total, 1)
    displayed_current = min(max(current, 0), max(total, 0))
    ratio = displayed_current / safe_total
    filled = int(ratio * width)
    percent = int(ratio * 100)
    return f"[{'█' * filled}{'░' * (width - filled)}] {percent:3d}% {displayed_current}/{total}"


def _show_progress(label: str, current: int, total: int, *, suffix: str = "") -> None:
    details = f"  {suffix}" if suffix else ""
    print(
        f"\r  {C.INFO}{label:<13}{C.RST} {C.OK}{_progress_bar(current, total)}{C.RST}{details}\033[K",
        end="",
        flush=True,
    )


def prompt_source() -> int:
    print(f"{C.BOLD}Откуда взять прокси?{C.RST}")
    print(f"  {C.BOLD}1{C.RST}  Спарсить свежие из Telegram-канала {C.DIM}(нужны VPN и вход в аккаунт){C.RST}")
    print(f"  {C.BOLD}2{C.RST}  Использовать список прокси proxies.txt {C.DIM}(VPN не нужен){C.RST}")
    print(f"     {C.DIM}Последнее обновление: {_format_last_updated(PUBLIC_PROXY_LIST_PATH)}{C.RST}\n")

    while True:
        choice = input("Источник [1/2]: ").strip()
        if choice in ("1", "2"):
            return int(choice)
        print(f"{C.FAIL}  Введите 1 или 2.{C.RST}")


def prompt_settings(source: int | None = None) -> RunSettings:
    if source is None:
        source = prompt_source()
    print(f"\n{C.BOLD}Что сделать?{C.RST}")
    print(f"  {C.BOLD}1{C.RST}  Найти N рабочих прокси")
    if source == SOURCE_TELEGRAM:
        print(f"  {C.BOLD}2{C.RST}  Проверить прокси из постов за последние X часов")
    else:
        print(f"  {C.BOLD}2{C.RST}  Обновить список прокси")
    print()

    if source == SOURCE_TELEGRAM:
        modes_by_choice = {
            MODE_FIND_TARGET: MODE_FIND_TARGET,
            MODE_CHECK_ALL: MODE_CHECK_ALL,
        }
    else:
        modes_by_choice = {
            MODE_FIND_TARGET: MODE_FIND_TARGET,
            MODE_CHECK_ALL: MODE_UPDATE_PUBLIC_LIST,
        }

    choices = "/".join(str(choice) for choice in sorted(modes_by_choice))
    while True:
        choice = input(f"Действие [{choices}]: ").strip()
        if choice.isdigit() and int(choice) in modes_by_choice:
            mode = modes_by_choice[int(choice)]
            break
        print(f"{C.FAIL}  Введите {', '.join(str(choice) for choice in sorted(modes_by_choice))}.{C.RST}")

    target_working: int | None = None
    since_hours: float | None = None
    if mode == MODE_FIND_TARGET:
        target_working = _ask_int("Сколько прокси найти? ")
    if source == SOURCE_TELEGRAM and mode == MODE_CHECK_ALL:
        since_hours = _ask_hours("За сколько последних часов брать посты? ")

    print()
    return RunSettings(
        source=source,
        mode=mode,
        target_working=target_working,
        since_hours=since_hours,
    )


# ── Вспомогательная функция для URL ──────────────────────────────────────────

def _open_url(url: str) -> None:
    if sys.platform == "darwin":
        subprocess.run(["open", url], check=False)
    elif sys.platform == "win32":
        subprocess.run(["start", url], shell=True, check=False)
    else:
        subprocess.run(["xdg-open", url], check=False)


async def _auto_add_proxies(proxies: list[api.Proxy]) -> None:
    loop = asyncio.get_running_loop()
    print(f"\n{C.BOLD}── Добавление прокси в Telegram{C.RST}\n")
    for i, proxy in enumerate(proxies, 1):
        print(f"  [{i}/{len(proxies)}] {proxy.server}:{proxy.port}")
        await loop.run_in_executor(None, _open_url, proxy.tg_link())
        await loop.run_in_executor(None, input, "  Нажмите «Подключиться» в Telegram, затем Enter...")
        print()


# ── Фазы ─────────────────────────────────────────────────────────────────────

async def _run_fetch(
    config: api.Config, settings: RunSettings, *, channel_client=None
) -> api.FetchResult:
    print(f"{C.BOLD}── Шаг 1: парсится канал{C.RST}")

    if settings.since_hours is not None:
        print(f"{C.DIM}  Парсится @{config.channel}, посты за последние {settings.since_hours:g}ч{C.RST}\n")
    else:
        print(f"{C.DIM}  Парсится @{config.channel}{C.RST}\n")

    def on_progress(event: api.FetchProgress) -> None:
        _show_progress(
            "Сканирование",
            event.scanned,
            config.max_scan_messages,
            suffix=f"найдено: {event.found}",
        )

    _show_progress("Сканирование", 0, config.max_scan_messages, suffix="найдено: 0")
    result = await api.fetch(
        config, since_hours=settings.since_hours, on_progress=on_progress,
        channel_client=channel_client, session_file=TELEGRAM_SESSION_FILE,
    )

    print()
    print(f"  {C.OK}Кандидатов найдено: {result.found}{C.RST}  {C.DIM}(просмотрено {result.scanned} постов){C.RST}")
    if result.found == 0:
        window = f" за последние {settings.since_hours:g}ч" if settings.since_hours else ""
        print(f"{C.WARN}  ⚠ Прокси-кандидаты не найдены{window}.{C.RST}")
    print()
    return result


async def _run_public_update(config: api.Config) -> None:
    print(f"{C.BOLD}── Обновляется список прокси{C.RST}")
    print(f"{C.DIM}  Источник: {api.PUBLIC_PROXY_LIST_URL}{C.RST}\n")
    _show_progress("Обновление", 0, 1)
    saved = await api.update_local_public_proxies(
        PUBLIC_PROXY_LIST_PATH,
        timeout=config.tcp_timeout,
    )
    _show_progress("Обновление", 1, 1, suffix=f"сохранено: {saved}")
    print()
    print(f"  {C.OK}Готово: сохранено {saved} прокси в {PUBLIC_PROXY_LIST_PATH}{C.RST}")
    print(f"  {C.DIM}Последнее обновление: {_format_last_updated(PUBLIC_PROXY_LIST_PATH)}{C.RST}\n")


async def _run_check(
    config: api.Config,
    settings: RunSettings,
    *,
    candidates: list[api.Proxy] | None = None,
) -> api.CheckResult:
    if settings.source == SOURCE_TELEGRAM:
        print(f"{C.BOLD}── Шаг 2: проверяется{C.RST}")
        print(f"{C.WARN}  VPN должен быть ВЫКЛЮЧЁН (подключение идёт с вашего реального IP){C.RST}")
    target = settings.target_working
    target_label = str(target) if target is not None else "все"
    print(f"{C.DIM}  Цель: {target_label}  |  таймаут: {config.tcp_timeout:g}с{C.RST}\n")

    return await _do_check(config, target_working=target, candidates=candidates)


async def _wait_for_vpn_disabled() -> None:
    print("─" * 55)
    print(f"{C.WARN}Выключите VPN и нажмите Enter для начала проверки...{C.RST}")
    await asyncio.get_running_loop().run_in_executor(None, input)
    print()


async def _do_check(
    config: api.Config,
    *,
    target_working: int | None = None,
    candidates: list[api.Proxy] | None = None,
) -> api.CheckResult:
    def on_event(event: api.ProxyChecked) -> None:
        if target_working is None:
            current, total = event.checked, event.total
            suffix = f"рабочих: {event.working}"
        else:
            current, total = event.working, target_working
            suffix = f"проверено: {event.checked}/{event.total}"
        _show_progress(
            "Проверка",
            current,
            total,
            suffix=suffix,
        )

    result = await api.check(config, candidates=candidates, target_working=target_working, on_event=on_event)

    if result.checked:
        print()
    print(f"\n  {C.OK}Рабочих: {len(result.working)}{C.RST}  {C.DIM}(проверено {result.checked}/{result.total}){C.RST}\n")
    return result


# ── Оркестрация ───────────────────────────────────────────────────────────────

async def run(
    settings: RunSettings, *, config: api.Config | None = None,
    fetch_result: api.FetchResult | None = None,
) -> None:
    config = config or api.Config.from_env()

    if settings.source == SOURCE_PUBLIC_LIST and settings.mode == MODE_CHECK_ALL:
        raise ValueError("Проверка всех прокси недоступна для источника proxies.txt")
    if settings.source == SOURCE_PUBLIC_LIST and settings.mode == MODE_UPDATE_PUBLIC_LIST:
        await _run_public_update(config)
        return
    if settings.source == SOURCE_PUBLIC_LIST:
        candidates = api.load_local_public_proxies(PUBLIC_PROXY_LIST_PATH)
        await _wait_for_vpn_disabled()
        check_result = await _run_check(config, settings, candidates=candidates)
        working = check_result.working
    else:
        if fetch_result is None:
            fetch_result = await _run_fetch(config, settings)
        if fetch_result.found == 0:
            return

        await _wait_for_vpn_disabled()

        check_result = await _run_check(config, settings)
        working = check_result.working

    if settings.target_working is not None and len(working) < settings.target_working:
        print(f"{C.WARN}  ⚠ Найдено только {len(working)} из {settings.target_working} — "
              f"кандидаты закончились.{C.RST}\n")

    if not working:
        print(f"{C.WARN}  Рабочих прокси не найдено. Попробуйте расширить диапазон или увеличить N.{C.RST}")
        return

    print(f"{C.BOLD}── Результат{C.RST}  {C.DIM}(ссылки вставлять в браузер){C.RST}\n")
    for result in working:
        print(f"{C.DIM}Пинг {result.latency_ms} мс{C.RST}")
        print(result.proxy.tg_link())
        print()

    if config.auto_add_to_telegram:
        await _auto_add_proxies([result.proxy for result in working])


async def interactive_loop(config: api.Config | None = None) -> None:
    config = config or api.Config.from_env()
    while True:
        source = prompt_source()
        try:
            if source == SOURCE_TELEGRAM:
                async with api.open_channel_session(config, TELEGRAM_SESSION_FILE) as client:
                    settings = prompt_settings(source)
                    fetched = await _run_fetch(config, settings, channel_client=client)
                await run(settings, config=config, fetch_result=fetched)
            else:
                await run(prompt_settings(source), config=config)
        except EOFError:
            return
        except Exception as error:
            print(f"\n{C.FAIL}  Ошибка: {error}{C.RST}")

        print(f"\n{C.BOLD}Нажмите Enter, чтобы вернуться в меню, или q, чтобы выйти.{C.RST}")
        choice = input(f"{C.DIM}> {C.RST}").strip().lower()
        if choice == "q":
            return
        print("\n" + "─" * 55 + "\n")


if __name__ == "__main__":
    try:
        asyncio.run(interactive_loop())
    except KeyboardInterrupt:
        print(f"\n{C.WARN}  Прервано.{C.RST}")
    except RuntimeError as e:
        print(f"\n{C.FAIL}  Ошибка: {e}{C.RST}")
    except Exception as e:
        print(f"\n{C.FAIL}  Неожиданная ошибка: {e}{C.RST}")
