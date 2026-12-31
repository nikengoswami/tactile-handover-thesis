import importlib.util
import unittest
from pathlib import Path

from reportlab.platypus import ListFlowable

SCRIPT = Path(__file__).resolve().parents[1] / "notes" / "make_thesis_study_guide_pdf.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("guide_builder", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BulletListTest(unittest.TestCase):
    def test_unordered_items_get_bullets_not_numbers(self):
        story = load_builder().parse_markdown(["- a", "- b"], 400)
        lists = [f for f in story if isinstance(f, ListFlowable)]
        self.assertEqual(lists[0]._start, "\u2022")

    def test_ordered_items_are_numbered(self):
        story = load_builder().parse_markdown(["1. a", "2. b"], 400)
        lists = [f for f in story if isinstance(f, ListFlowable)]
        self.assertEqual(lists[0]._start, "1")


if __name__ == "__main__":
    unittest.main()
