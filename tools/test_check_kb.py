import unittest

from check_kb import defects


class KnowledgeBaseTest(unittest.TestCase):
    def test_wrapped_fact(self):
        self.assertEqual(list(defects("- Fact that spans\n  two lines (tree.c; 2024-02-29).")), [])

    def test_missing_and_invalid_citations(self):
        text = "- No source or date.\n- Bad date (tree.c; 2026-02-29).\n- Missing source (; 2026-12-01)."
        self.assertEqual([line for line, _ in defects(text)], [1, 2, 3])

    def test_tables_each_need_provenance(self):
        text = ("Sources: the DTS (verified 2026-12-01).\n\n"
                "| Board |\n| --- |\n| J413 |\n\n"
                "| Other board |\n| --- |\n| J700 |")
        self.assertEqual([line for line, _ in defects(text)], [7])

    def test_source_does_not_cross_sections(self):
        text = ("Source: tree.c (verified 2026-12-01).\n\n"
                "## Another section\n\n| Board |\n| --- |")
        self.assertEqual([line for line, _ in defects(text)], [5])

    def test_table_without_outer_pipes_needs_provenance(self):
        table = "Board | Fact\n--- | :---: \nJ413 | example"
        self.assertEqual([line for line, _ in defects(table)], [1])
        self.assertEqual(list(defects("Source: DTS (verified 2026-12-01).\n\n" + table)), [])

    def test_pipe_in_prose_is_not_a_table(self):
        self.assertEqual(list(defects("Use A | B.\nThis is a paragraph.")), [])
