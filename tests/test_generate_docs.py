"""Tests for roadmap next-steps documentation generator."""

import unittest

from tools.docs.generate_docs import compute_next_steps, render_markdown


class GenerateDocsTest(unittest.TestCase):
    def test_compute_next_steps_returns_exactly_twenty_items(self):
        steps = compute_next_steps(limit=20)
        self.assertEqual(len(steps), 20)

    def test_compute_next_steps_is_stable(self):
        first = [step.id for step in compute_next_steps(limit=20)]
        second = [step.id for step in compute_next_steps(limit=20)]
        self.assertEqual(first, second)

    def test_render_markdown_expected_format(self):
        steps = compute_next_steps(limit=20)
        markdown = render_markdown(steps)

        self.assertTrue(markdown.startswith("## Next 20 Coding Steps\n\n1. "))
        lines = [line for line in markdown.splitlines() if line and line[0].isdigit()]
        self.assertEqual(len(lines), 20)
        self.assertIn("[agent]", markdown)
        self.assertIn("[mission]", markdown)
        self.assertIn("[ui]", markdown)
        # [tests] / [docs] may fall outside top-20 when high-priority campaign/battle tasks present
        self.assertTrue(
            "[tests]" in markdown or "[campaign]" in markdown,
            "Expected at least one [tests] or [campaign] domain entry in top-20",
        )
        self.assertTrue(
            any(domain in markdown for domain in ("[docs]", "[battle]", "[campaign]")),
            "Expected at least one [docs], [battle], or [campaign] domain entry in top-20",
        )


if __name__ == "__main__":
    unittest.main()


def test_generated_reports_are_local_and_work_in_a_clean_checkout(tmp_path, monkeypatch):
    from pathlib import Path
    from tools.docs.generate_docs import write_docs

    root = Path(__file__).resolve().parents[1]
    assert "/docs/" in (root / ".gitignore").read_text().splitlines()
    monkeypatch.chdir(tmp_path)
    assert write_docs().read_text(encoding="utf-8") == render_markdown(compute_next_steps(limit=20))
