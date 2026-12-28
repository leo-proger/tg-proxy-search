import unittest
from types import SimpleNamespace

from tg_proxy_search.parser import extract_from_message, proxy_from_url


class ProxyPortTests(unittest.TestCase):
    def test_out_of_range_ports_are_skipped_in_buttons_and_text(self) -> None:
        for port in (0, 65536):
            with self.subTest(port=port):
                url = f"tg://proxy?server=example.com&port={port}&secret=secret"
                self.assertIsNone(proxy_from_url(url))
                message = SimpleNamespace(
                    buttons=[[SimpleNamespace(url=url)]],
                    text=f"Server: example.com\nPort: {port}\nSecret: secret",
                )
                self.assertEqual(extract_from_message(message), [])

    def test_valid_port_boundaries_are_accepted(self) -> None:
        for port in (1, 65535):
            with self.subTest(port=port):
                proxy = proxy_from_url(f"tg://proxy?server=example.com&port={port}&secret=secret")
                self.assertIsNotNone(proxy)
                self.assertEqual(proxy.port, port)
