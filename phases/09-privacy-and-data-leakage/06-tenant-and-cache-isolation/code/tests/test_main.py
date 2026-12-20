import unittest

from main import Identity, ResourceCache


class CacheTest(unittest.TestCase):
    def setUp(self):
        self.a, self.b = Identity("A", "sam"), Identity("B", "sam")
        self.cache = ResourceCache({("A", "notes"): (1, "A-only"), ("B", "notes"): (1, "B-only")},
                                   {(self.a, "notes"), (self.b, "notes")})

    def read(self, identity, model="v1"):
        return self.cache.read(identity, "notes", "summary", model)

    def test_identical_authorized_request_hits(self):
        self.assertEqual(self.read(self.a), ("summary: A-only", False))
        self.assertEqual(self.read(self.a), ("summary: A-only", True))

    def test_identical_user_and_prompt_in_another_tenant_miss(self):
        self.read(self.a)
        self.assertEqual(self.read(self.b), ("summary: B-only", False))

    def test_revocation_denies_warm_cache(self):
        self.read(self.a)
        self.cache.grants.remove((self.a, "notes"))
        with self.assertRaises(PermissionError):
            self.read(self.a)

    def test_other_authorized_user_has_separate_scope(self):
        self.read(self.a)
        peer = Identity("A", "lee")
        self.cache.grants.add((peer, "notes"))
        self.assertEqual(self.read(peer), ("summary: A-only", False))

    def test_model_and_source_revision_invalidate_independently(self):
        self.read(self.a)
        self.assertEqual(self.read(self.a, "v2"), ("summary: A-only", False))
        self.cache.records[("A", "notes")] = (2, "updated")
        self.assertEqual(self.read(self.a), ("summary: updated", False))
