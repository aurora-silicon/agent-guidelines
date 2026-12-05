import unittest

from check_kb import defects


class KnowledgeBaseTest(unittest.TestCase):
    def test_wrapped_fact(self):
        self.assertEqual(list(defects("- Fact that spans\n  two lines (tree.c; 2024-02-29).")), [])

    def test_missing_and_invalid_citations(self):
        text = "- No source or date.\n- Bad date (tree.c; 2026-02-29).\n- Missing source (; 2026-12-01)."
        self.assertEqual([line for line, _ in defects(text)], [1, 2, 3])

    def test_tables_each_need_provenance(self):
        text = "Sources: the DTS (verified 2026-12-01).\n\n| board |\n\n| other board |"
        self.assertEqual([line for line, _ in defects(text)], [5])

    def test_source_does_not_cross_sections(self):
        text = "Source: tree.c (verified 2026-12-01).\n\n## Another section\n\n| board |"
        self.assertEqual([line for line, _ in defects(text)], [5])
