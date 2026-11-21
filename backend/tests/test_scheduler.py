import unittest
from app.services.scheduler import CampaignBatchDispatcher


class TestCampaignBatchDispatcher(unittest.TestCase):
    def setUp(self):
        self.dispatcher = CampaignBatchDispatcher(batch_size=3, max_retries=2, retry_delay_ms=1)
        self.recipients = [{"id": f"rec_{i}", "email": f"user{i}@example.com"} for i in range(7)]

    def test_chunking_logic(self):
        chunks = self.dispatcher.chunk_recipients(self.recipients)
        self.assertEqual(len(chunks), 3)  # 3 + 3 + 1
        self.assertEqual(len(chunks[0]), 3)
        self.assertEqual(len(chunks[1]), 3)
        self.assertEqual(len(chunks[2]), 1)

    def test_successful_dispatch_all(self):
        delivered = []

        def mock_sender(rec):
            delivered.append(rec["id"])
            return True

        result = self.dispatcher.dispatch_all(self.recipients, mock_sender)
        self.assertEqual(result["total_recipients"], 7)
        self.assertEqual(result["total_dispatched"], 7)
        self.assertEqual(result["total_failed"], 0)
        self.assertEqual(result["total_batches"], 3)
        self.assertEqual(len(delivered), 7)

    def test_retry_on_initial_failure_then_succeeds(self):
        attempt_counts = {}

        def flaking_sender(rec):
            rid = rec["id"]
            attempt_counts[rid] = attempt_counts.get(rid, 0) + 1
            if attempt_counts[rid] == 1:
                return False  # fail first attempt
            return True  # succeed on retry

        res = self.dispatcher.dispatch_batch([{"id": "flaky_1"}], flaking_sender)
        self.assertEqual(res["dispatched_count"], 1)
        self.assertEqual(res["failed_count"], 0)
        self.assertEqual(res["dispatched"][0]["attempts"], 2)

    def test_persistent_failure_recorded(self):
        def always_fail(rec):
            return False

        res = self.dispatcher.dispatch_batch([{"id": "bad_1"}], always_fail)
        self.assertEqual(res["dispatched_count"], 0)
        self.assertEqual(res["failed_count"], 1)
        self.assertEqual(res["failed"][0]["status"], "FAILED")
        self.assertEqual(res["failed"][0]["attempts"], 2)


if __name__ == "__main__":
    unittest.main()
