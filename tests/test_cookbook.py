import unittest
from agents.client_tools import PeopleSearchHTTP, estimate_delivery_credits, filter_verified_contacts
from agents.sdr_langgraph import run_sdr_pipeline


class FakeClient(PeopleSearchHTTP):
    def __init__(self, balance=100):
        super().__init__(api_key="sk_sift_fake")
        self._balance = balance
        self.calls = []

    def search_people(self, query, limit=5):
        self.calls.append(("search", query, limit))
        return {"ok": True, "total": 120, "results": [{"title": "VP Sales"}]}

    def check_credits(self):
        self.calls.append(("credits",))
        return {"ok": True, "balance": self._balance}

    def deliver_people(self, query, count=5, with_email=True):
        self.calls.append(("deliver", query, count, with_email))
        return {
            "ok": True,
            "profiles": [
                {"name": "Jane Doe", "email": "jane@acme.com"},
                {"name": "John Smith", "email": None},
            ],
        }


class TestLangChainCookbook(unittest.TestCase):
    def test_credit_estimation_and_filter(self):
        self.assertEqual(estimate_delivery_credits(10, True), 20)
        self.assertEqual(estimate_delivery_credits(10, False), 10)
        filtered = filter_verified_contacts([{"name": "A", "email": "a@b.com"}, {"name": "B"}])
        self.assertEqual(len(filtered), 1)

    def test_pipeline_runs_and_enforces_budget(self):
        ok_client = FakeClient(balance=50)
        res = run_sdr_pipeline("VP Sales fintech NYC", count=5, with_email=True, client=ok_client)
        self.assertEqual(res["status"], "completed")
        self.assertEqual(len(res["verified_contacts"]), 1)

        low_client = FakeClient(balance=2)
        low = run_sdr_pipeline("VP Sales fintech NYC", count=5, with_email=True, client=low_client)
        self.assertFalse(low["budget_ok"])
        self.assertIn("pricing", low["status"])


if __name__ == "__main__":
    unittest.main()
