#!/usr/bin/env python3
"""
test_check_cdn.py — the canary believes a failure only when it persists

Run:
    python3 scripts/test_check_cdn.py
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
import check_cdn  # noqa: E402
from ipa_plist import HttpResp  # noqa: E402


class Retry(unittest.TestCase):
    def ask(self, *statuses):
        replies = [HttpResp(s, {}, None) for s in statuses]
        with mock.patch.object(check_cdn, "http_request", side_effect=replies) as http, \
                mock.patch.object(check_cdn.time, "sleep"):
            return check_cdn._head_status("https://dl.strem.io/x.ipa"), http.call_count

    def test_one_bad_gateway_is_not_an_outage(self):
        self.assertEqual(self.ask(504, 200), (200, 2))

    def test_a_healthy_file_is_asked_once(self):
        self.assertEqual(self.ask(200), (200, 1))

    def test_a_persistent_failure_is_reported(self):
        self.assertEqual(self.ask(504, None, 404), (404, 3))


if __name__ == "__main__":
    unittest.main(verbosity=2)
