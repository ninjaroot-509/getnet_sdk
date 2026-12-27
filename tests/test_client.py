from unittest import TestCase
from unittest.mock import Mock

from getnet_sdk.client import GetnetClient


class CheckoutTests(TestCase):
    def test_checkout_preserves_utc_formats_and_amount(self):
        session = Mock()
        session.post.return_value.json.return_value = {"requestId": 7}
        client = GetnetClient("demo", "fixture", "https://example.invalid", session=session)
        self.assertEqual(client.create_session("order", 350), {"requestId": 7})
        args, kwargs = session.post.call_args
        self.assertEqual(args[0], client.TEST_BASE + "/session/")
        body = kwargs["json"]
        self.assertEqual(body["payment"]["amount"], {"currency": "CLP", "total": 350})
        self.assertTrue(body["auth"]["seed"].endswith("-00:00"))
        self.assertTrue(body["expiration"].endswith("+00:00"))

    def test_error_is_returned_without_retry(self):
        session = Mock()
        session.post.return_value = Mock(ok=False, text="unavailable", status_code=503)
        client = GetnetClient("demo", "fixture", "https://example.invalid", session=session)
        self.assertEqual(client.get_request_information("7"), {"status": 503, "error": "unavailable"})
        session.post.assert_called_once()
