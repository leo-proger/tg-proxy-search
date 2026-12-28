from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from tg_proxy_search.config import Config
from tg_proxy_search.core import check, fetch
from tg_proxy_search.models import Proxy


class FetchLoginTests(unittest.IsolatedAsyncioTestCase):
    async def test_login_is_only_requested_for_an_unauthorized_interactive_session(self) -> None:
        for authorized, interactive in ((False, True), (True, True), (False, False)):
            with self.subTest(authorized=authorized, interactive=interactive):
                client = MagicMock()
                client.connect = AsyncMock()
                client.disconnect = AsyncMock()
                client.get_me = AsyncMock(return_value=object() if authorized else None)
                client.start = AsyncMock()
                with tempfile.TemporaryDirectory() as directory:
                    config = Config(candidates_file=str(Path(directory) / "proxies.json"))
                    with patch("tg_proxy_search.core.TelegramClient", return_value=client) as factory:
                        if not authorized and not interactive:
                            with self.assertRaisesRegex(RuntimeError, "Session not authorized"):
                                await fetch(config)
                        else:
                            await fetch(config, interactive_login=interactive)
                        factory.assert_called_once_with("telethon", config.api_id, config.api_hash)
                if interactive and not authorized:
                    client.start.assert_awaited_once()
                else:
                    client.start.assert_not_awaited()
                client.disconnect.assert_awaited_once()


class CheckResultLatencyTests(unittest.IsolatedAsyncioTestCase):
    def test_nonpositive_concurrency_is_rejected(self) -> None:
        for value in (0, -1):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "PROXY_CHECK_CONCURRENCY"):
                Config(proxy_check_concurrency=value)

    async def test_unexpected_checker_error_is_reported(self) -> None:
        proxy = Proxy("example.com", 443, "secret")
        with patch("tg_proxy_search.core.check_proxy", side_effect=RuntimeError("checker failed")):
            with self.assertRaisesRegex(RuntimeError, "checker failed"):
                await check(self.config(), candidates=[proxy])

    def config(self) -> Config:
        return Config(api_id=1, api_hash="hash", proxy_check_concurrency=1)

    async def test_successful_check_keeps_proxy_with_latency(self) -> None:
        proxy = Proxy("working.example", 443, "secret")

        async def successful_check(*_args: object) -> int:
            return 87

        with patch("tg_proxy_search.core.check_proxy", new=successful_check):
            result = await check(self.config(), candidates=[proxy])

        self.assertEqual(result.working[0].proxy, proxy)
        self.assertEqual(result.working[0].latency_ms, 87)

    async def test_failed_check_has_no_working_proxy_with_latency(self) -> None:
        proxy = Proxy("failed.example", 443, "secret")

        async def failed_check(*_args: object) -> None:
            return None

        with patch("tg_proxy_search.core.check_proxy", new=failed_check):
            result = await check(self.config(), candidates=[proxy])

        self.assertEqual(result.working, [])

    async def test_retry_uses_latency_of_successful_attempt(self) -> None:
        proxy = Proxy("retry.example", 443, "secret")
        attempts = iter([None, 143])

        async def retrying_check(*_args: object) -> int | None:
            return next(attempts)

        with patch("tg_proxy_search.core.check_proxy", new=retrying_check):
            result = await check(self.config(), candidates=[proxy])

        self.assertEqual(result.working[0].latency_ms, 143)

    async def test_working_proxies_are_sorted_by_latency(self) -> None:
        slow = Proxy("slow.example", 443, "secret")
        fast = Proxy("fast.example", 443, "secret")
        latencies = iter([291, 87])

        async def successful_check(*_args: object) -> int:
            return next(latencies)

        with patch("tg_proxy_search.core.check_proxy", new=successful_check):
            result = await check(self.config(), candidates=[slow, fast])

        self.assertEqual([item.proxy for item in result.working], [fast, slow])
        self.assertEqual([item.latency_ms for item in result.working], [87, 291])

    async def test_targeted_result_is_sorted_by_latency(self) -> None:
        slow = Proxy("slow.example", 443, "secret")
        fast = Proxy("fast.example", 443, "secret")
        latencies = iter([291, 87])

        async def successful_check(*_args: object) -> int:
            return next(latencies)

        with patch("tg_proxy_search.core.check_proxy", new=successful_check):
            result = await check(self.config(), candidates=[slow, fast], target_working=2)

        self.assertEqual([item.proxy for item in result.working], [fast, slow])


if __name__ == "__main__":
    unittest.main()
