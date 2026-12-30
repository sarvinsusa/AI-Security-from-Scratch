import unittest

from main import Worker, review


class WorkerTest(unittest.TestCase):
    def test_bounded_worker(self):
        self.assertEqual(review(Worker(memory_mib=1024)), ())

    def test_nonroot_does_not_compensate_for_privilege(self):
        self.assertEqual(review(Worker(privileged=True)), ("privileged-mode",))

    def test_root_and_writable_root_are_independent(self):
        self.assertEqual(review(Worker(uid=0, read_only_root=False)),
                         ("non-root-required", "writable-root"))

    def test_host_mount_is_not_a_model_volume(self):
        self.assertEqual(review(Worker(host_mounts=("/models",))), ("host-mount",))

    def test_memory_must_be_bounded(self):
        for limit in (0, 1025):
            with self.subTest(limit=limit):
                self.assertEqual(review(Worker(memory_mib=limit)), ("memory-limit",))
