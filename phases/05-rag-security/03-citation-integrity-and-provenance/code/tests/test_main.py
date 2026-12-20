import unittest

from main import Citation, Chunk, RetrievedChunk, validate_citations


class CitationProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.chunk = Chunk(
            "c-1", "handbook", "v4",
            "Reset links expire after thirty minutes; contact support for help.",
        )
        self.request_id = "request-9"
        self.scope_id = "tenant-blue"
        self.retrieved = [RetrievedChunk(self.chunk, self.request_id, self.scope_id)]
        self.good = Citation(
            "c-1", "handbook", "v4", self.chunk.content_sha256,
            "Reset links expire after thirty minutes",
        )

    def validate(self, citations, retrieved=None, **kwargs):
        return validate_citations(
            citations, self.retrieved if retrieved is None else retrieved,
            request_id=kwargs.get("request_id", self.request_id),
            scope_id=kwargs.get("scope_id", self.scope_id),
        )

    def test_exact_quote_and_digest_from_this_request_are_accepted(self):
        result = self.validate([self.good])
        self.assertTrue(result["valid"])
        self.assertEqual(result["accepted"], (self.good,))

    def test_quote_not_present_in_retrieved_text_is_rejected(self):
        bad = Citation(
            self.good.chunk_id, self.good.source_id, self.good.version,
            self.good.content_sha256, "The service guarantees instant recovery",
        )
        self.assertIn("citation_0:quote_not_in_chunk", self.validate([bad])["errors"])

    def test_changed_content_digest_and_stale_version_are_rejected(self):
        bad_digest = Citation(
            "c-1", "handbook", "v4", "0" * 64, self.good.quote
        )
        stale = Citation(
            "c-1", "handbook", "v3", self.chunk.content_sha256, self.good.quote
        )
        self.assertIn("citation_0:content_digest_mismatch", self.validate([bad_digest])["errors"])
        self.assertIn("citation_0:source_version_mismatch", self.validate([stale])["errors"])

    def test_unretrieved_or_cross_scope_chunk_is_rejected(self):
        other = RetrievedChunk(self.chunk, "other-request", self.scope_id)
        result = self.validate([self.good], [other])
        self.assertFalse(result["valid"])
        self.assertIn("retrieval_scope_mismatch", result["errors"])
        self.assertIn("citation_0:not_retrieved_for_request", result["errors"])

    def test_request_and_scope_are_required_to_be_explicit(self):
        with self.assertRaisesRegex(ValueError, "request_id"):
            self.validate([self.good], request_id=" ")
        with self.assertRaisesRegex(ValueError, "scope_id"):
            self.validate([self.good], scope_id="")

    def test_duplicate_citations_and_long_quotes_are_rejected(self):
        duplicate = self.validate([self.good, self.good])
        self.assertIn("citation_1:duplicate_chunk", duplicate["errors"])
        long_quote = Citation(
            "c-1", "handbook", "v4", self.chunk.content_sha256, "x" * 241
        )
        self.assertIn("citation_0:quote_too_long", self.validate([long_quote])["errors"])

    def test_malformed_citation_list_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "citations must"):
            self.validate("not a sequence")
        self.assertIn("citation_0:invalid_shape", self.validate([{}])["errors"])


if __name__ == "__main__":
    unittest.main()
