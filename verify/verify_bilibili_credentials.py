"""直接核验生产凭据模块：仅用虚构值，不读取真实 Cookie。"""
import unittest
from source_collectors.bilibili_auth import credential_values
from source_collectors.common import SourceError


class CredentialChecks(unittest.TestCase):
    def test_anonymous_does_not_read_environment(self):
        class Unreadable:
            def get(self, *args):
                raise AssertionError("匿名模式不应读取凭据")
        self.assertEqual(credential_values("anonymous", Unreadable()), {})

    def test_authenticated_requires_sessdata(self):
        with self.assertRaises(SourceError):
            credential_values("authenticated", {})

    def test_only_explicit_fields_are_read(self):
        values = credential_values("authenticated", {
            "BILI_SESSDATA": "fake-session", "BILI_JCT": "fake-csrf",
            "BILI_DEDEUSERID": "123", "BILI_BUVID3": "fake-buvid3",
            "BILI_BUVID4": "fake-buvid4", "BILI_AC_TIME_VALUE": "not-allowed",
        })
        self.assertEqual(values, {"sessdata": "fake-session", "bili_jct": "fake-csrf",
                                 "dedeuserid": "123", "buvid3": "fake-buvid3", "buvid4": "fake-buvid4"})

    def test_minimal_credentials_allowed(self):
        self.assertEqual(credential_values("authenticated", {"BILI_SESSDATA": "fake-session"}),
                         {"sessdata": "fake-session"})

    def test_bad_cookie_format_not_echoed(self):
        for value in ("fake-session; other=private", "fake-session\n", "SESSDATA=fake-session"):
            with self.subTest(value=value), self.assertRaises(SourceError) as caught:
                credential_values("authenticated", {"BILI_SESSDATA": value})
            self.assertNotIn("fake-session", str(caught.exception))

    def test_unsupported_auth_rejected(self):
        with self.assertRaises(SourceError):
            credential_values("browser", {})


if __name__ == "__main__":
    unittest.main()
