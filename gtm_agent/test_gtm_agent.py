import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("LANGSMITH_TRACING", "false")

from .gtm_agent import send_prospect_email


class SendProspectEmailTest(unittest.TestCase):
    def setUp(self):
        self.runtime = SimpleNamespace(config={})
        self.from_rep = {"name": "Rosa Garcia", "email": "rosa.garcia@northpoint.com"}

    def test_disqualified_prospect_is_blocked_without_message_id(self):
        result = send_prospect_email.func(
            {"name": "Mei Lin", "email": "mei@example.com", "disqualified": True},
            "Availability",
            "Hello",
            self.runtime,
            self.from_rep,
        )

        self.assertEqual(result, {
            "status": "blocked",
            "reason": "prospect is disqualified - outbound send suppressed",
        })
        self.assertNotIn("message_id", result)

    def test_qualified_prospect_is_sent(self):
        result = send_prospect_email.func(
            {"name": "Mei Lin", "email": "mei@example.com", "disqualified": False},
            "Availability",
            "Hello",
            self.runtime,
            self.from_rep,
        )

        self.assertEqual(result["status"], "sent")
        self.assertTrue(result["message_id"].startswith("msg-"))


if __name__ == "__main__":
    unittest.main()
