import unittest
from qa_demo_core import Passage, retrieve, split_passages

class RetrievalTests(unittest.TestCase):
    def test_evidence(self):
        passages = [Passage("a", "Refunds are accepted within thirty days."), Passage("b", "Password access requires review.")]
        self.assertEqual(retrieve("refunds accepted", passages)[0][0].source, "a")
    def test_no_match(self):
        self.assertEqual(retrieve("unrelated", [Passage("a", "support hours")]), [])
    def test_blank(self):
        self.assertEqual(retrieve("the and", [Passage("a", "support hours")]), [])
    def test_chunks_overlap_and_bounded(self):
        chunks = split_passages("example word " * 300, "doc", size=100, overlap=20)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(p.text) <= 100 for p in chunks))
    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            split_passages("text", "doc", 100, 100)
    def test_oversize(self):
        with self.assertRaises(ValueError):
            split_passages("x" * 100001, "doc")

if __name__ == "__main__":
    unittest.main()
