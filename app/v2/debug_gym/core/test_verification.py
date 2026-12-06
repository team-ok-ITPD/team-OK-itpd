# [Backend Dev] Tests for the bounded submission-verification gate
import threading
import time

from django.test import SimpleTestCase

from .runtime import gate as runtime_gate
from .verification import VerificationBusy, VerificationGate


class VerificationGateTests(SimpleTestCase):
    def hold(self, gate, count):
        """Occupy `count` slots on background threads until the returned event is set."""
        release = threading.Event()
        entered = threading.Barrier(count + 1)
        threads = []

        def run():
            with gate.slot():
                entered.wait()
                release.wait(5)

        for _ in range(count):
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            threads.append(thread)
        entered.wait(5)
        self.addCleanup(lambda: [release.set(), *[thread.join(5) for thread in threads]])
        return release

    def test_rejects_invalid_limits(self):
        for args in ((0, 1, 1), (1, -1, 1), (1, 1, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                VerificationGate(*args)

    def test_waiting_request_runs_when_a_runner_frees(self):
        gate = VerificationGate(concurrency=1, queue_size=1, wait_timeout=5)
        release = self.hold(gate, 1)
        threading.Timer(0.2, release.set).start()
        started = time.monotonic()
        with gate.slot():
            waited = time.monotonic() - started
        self.assertGreaterEqual(waited, 0.15)

    def test_full_queue_is_rejected_at_once(self):
        gate = VerificationGate(concurrency=1, queue_size=0, wait_timeout=5)
        self.hold(gate, 1)
        started = time.monotonic()
        with self.assertRaisesMessage(VerificationBusy, "busy"):
            with gate.slot():
                pass
        self.assertLess(time.monotonic() - started, 1)

    def test_waiting_request_gives_up_after_timeout(self):
        gate = VerificationGate(concurrency=1, queue_size=1, wait_timeout=0.2)
        self.hold(gate, 1)
        started = time.monotonic()
        with self.assertRaises(VerificationBusy):
            with gate.slot():
                pass
        self.assertGreaterEqual(time.monotonic() - started, 0.15)

    def test_slot_is_released_after_an_error(self):
        gate = VerificationGate(concurrency=1, queue_size=0, wait_timeout=0)
        with self.assertRaises(ZeroDivisionError):
            with gate.slot():
                1 / 0
        with gate.slot():
            pass

    def test_runtime_uses_documented_limits(self):
        # ADR-004 and the QR-02 evidence rely on 2 running, 8 waiting, 10 s wait.
        self.assertEqual(runtime_gate.runners._initial_value, 2)
        self.assertEqual(runtime_gate.capacity._initial_value, 10)
        self.assertEqual(runtime_gate.wait_timeout, 10)
