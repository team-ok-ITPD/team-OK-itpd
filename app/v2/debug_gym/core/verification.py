# [Backend Dev] Bound concurrent submission checks and their waiting queue (moved from app/adel_b)
"""Limit how many isolated test runs start at once and how many may wait."""

import threading
from contextlib import contextmanager


class VerificationError(RuntimeError):
    pass


class VerificationBusy(VerificationError):
    pass


class VerificationGate:
    """Bound running verifications and the requests waiting for a runner."""

    def __init__(self, concurrency, queue_size, wait_timeout):
        if concurrency < 1 or queue_size < 0 or wait_timeout < 0:
            raise ValueError("Verification concurrency must be positive; queue limits cannot be negative.")
        self.capacity = threading.BoundedSemaphore(concurrency + queue_size)
        self.runners = threading.BoundedSemaphore(concurrency)
        self.wait_timeout = wait_timeout

    @contextmanager
    def slot(self):
        if not self.capacity.acquire(blocking=False):
            raise VerificationBusy("Submission verification is busy. Try again shortly.")
        running = False
        try:
            running = self.runners.acquire(timeout=self.wait_timeout)
            if not running:
                raise VerificationBusy("Submission verification is busy. Try again shortly.")
            yield
        finally:
            if running:
                self.runners.release()
            self.capacity.release()
