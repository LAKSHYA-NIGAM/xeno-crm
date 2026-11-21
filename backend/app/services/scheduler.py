"""
Campaign Batch Dispatcher & Queue Worker
Chunks recipients, applies simulated delivery with exponential backoff,
and records execution metrics.
"""

import time
from typing import Any, Callable, Dict, List, Optional


class CampaignBatchDispatcher:
    def __init__(self, batch_size: int = 50, max_retries: int = 3, retry_delay_ms: int = 10):
        self.batch_size = max(1, batch_size)
        self.max_retries = max_retries
        self.retry_delay_ms = retry_delay_ms

    def chunk_recipients(self, recipients: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """Splits recipient list into batches of size <= batch_size."""
        return [recipients[i:i + self.batch_size] for i in range(0, len(recipients), self.batch_size)]

    def dispatch_batch(
        self,
        batch: List[Dict[str, Any]],
        sender_func: Callable[[Dict[str, Any]], bool]
    ) -> Dict[str, Any]:
        """
        Dispatches a single batch of recipients using the provided delivery function.
        Applies retries with backoff on failure.
        """
        dispatched = []
        failed = []

        for recipient in batch:
            success = False
            attempts = 0
            while attempts < self.max_retries and not success:
                attempts += 1
                try:
                    success = sender_func(recipient)
                except Exception:
                    success = False
                
                if not success and attempts < self.max_retries and self.retry_delay_ms > 0:
                    time.sleep((self.retry_delay_ms * (2 ** (attempts - 1))) / 1000.0)

            if success:
                dispatched.append({"id": recipient.get("id"), "attempts": attempts, "status": "DELIVERED"})
            else:
                failed.append({"id": recipient.get("id"), "attempts": attempts, "status": "FAILED"})

        return {
            "batch_size": len(batch),
            "dispatched_count": len(dispatched),
            "failed_count": len(failed),
            "dispatched": dispatched,
            "failed": failed
        }

    def dispatch_all(
        self,
        recipients: List[Dict[str, Any]],
        sender_func: Callable[[Dict[str, Any]], bool]
    ) -> Dict[str, Any]:
        """Processes all recipients across batches and aggregates results."""
        start_time = time.time()
        batches = self.chunk_recipients(recipients)
        total_dispatched = 0
        total_failed = 0
        batch_results = []

        for batch in batches:
            res = self.dispatch_batch(batch, sender_func)
            total_dispatched += res["dispatched_count"]
            total_failed += res["failed_count"]
            batch_results.append(res)

        elapsed_ms = round((time.time() - start_time) * 1000, 2)
        return {
            "total_recipients": len(recipients),
            "total_dispatched": total_dispatched,
            "total_failed": total_failed,
            "total_batches": len(batches),
            "elapsed_ms": elapsed_ms,
            "batches": batch_results
        }
