import unittest

from policy import Principal
from retrieval import Document, Evidence, recall_at_k, retrieve


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.viewer = Principal("demo-user", "tenant-a", frozenset({"viewer"}))
        self.admin = Principal("demo-admin", "tenant-a", frozenset({"admin"}))
        self.docs = [
            Document("a-reset", "tenant-a", "Reset password using self service."),
            Document("a-vpn", "tenant-a", "VPN connectivity troubleshooting."),
            Document("a-mfa", "tenant-a", "Reset MFA after identity verification."),
            Document("b-private", "tenant-b", "Reset password MFA private procedure."),
        ]

    def test_relevant_authorized_docs_ranked(self):
        actual = retrieve(self.viewer, "RESET password", self.docs)
        self.assertEqual([x.document_id for x in actual], ["a-reset", "a-mfa"])
        self.assertEqual([x.score for x in actual], [2, 1])

    def test_cross_tenant_never_displaces_allowed_result(self):
        actual = retrieve(self.admin, "reset password MFA", self.docs, top_k=1)
        # Unauthorized b-private matches all three terms but may never rank.
        self.assertEqual(actual[0].document_id, "a-mfa")
        self.assertNotIn("private", actual[0].text)

    def test_only_unauthorized_relevant_evidence_abstains(self):
        self.assertEqual(retrieve(self.viewer, "private procedure", self.docs), ())

    def test_no_overlap_abstains(self):
        self.assertEqual(retrieve(self.viewer, "elephant", self.docs), ())

    def test_blank_or_punctuation_only_abstains(self):
        self.assertEqual(retrieve(self.viewer, " !!! ", self.docs), ())

    def test_anonymous_or_unknown_role_abstains(self):
        stranger = Principal("demo-user", "tenant-a", frozenset({"unknown"}))
        self.assertEqual(retrieve(None, "reset", self.docs), ())
        self.assertEqual(retrieve(stranger, "reset", self.docs), ())

    def test_deterministic_tie_break(self):
        first = retrieve(self.viewer, "reset", self.docs)
        second = retrieve(self.viewer, "reset", list(reversed(self.docs)))
        self.assertEqual(first, second)
        self.assertEqual([x.document_id for x in first], ["a-mfa", "a-reset"])

    def test_top_k_bounded(self):
        for value in (0, 11, True, 1.5):
            with self.assertRaises(ValueError):
                retrieve(self.viewer, "reset", self.docs, top_k=value)

    def test_query_bounded(self):
        for value in (None, "x" * 501):
            with self.assertRaises(ValueError):
                retrieve(self.viewer, value, self.docs)

    def test_duplicate_authorized_ids_rejected(self):
        docs = self.docs + [Document("a-reset", "tenant-a", "Conflicting text.")]
        with self.assertRaises(ValueError):
            retrieve(self.viewer, "reset", docs)

    def test_duplicate_ids_in_denied_tenant_do_not_affect_retrieval(self):
        docs = self.docs + [Document("a-reset", "tenant-b", "Secret text.")]
        self.assertEqual(retrieve(self.viewer, "reset", docs), retrieve(self.viewer, "reset", self.docs))

    def test_recall_at_k_uses_gold_set(self):
        expected = frozenset({"a-reset", "a-mfa"})
        self.assertEqual(recall_at_k(retrieve(self.viewer, "reset", self.docs, top_k=2), expected), 1.0)
        self.assertEqual(recall_at_k(retrieve(self.viewer, "reset", self.docs, top_k=1), expected), 0.5)

    def test_recall_empty_gold_set_requires_abstention_test(self):
        with self.assertRaises(ValueError):
            recall_at_k((), frozenset())

    def test_repeated_evidence_does_not_inflate_recall(self):
        repeated = Evidence("a-reset", "Reset password", 1)
        self.assertEqual(recall_at_k((repeated, repeated), frozenset({"a-reset","a-mfa"})), 0.5)


if __name__ == "__main__":
    unittest.main()
