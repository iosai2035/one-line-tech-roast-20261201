"""Tests for the Roast Selection Engine (main.py).

Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import contextlib
import io
import os
import sys
import tempfile
import unittest
from functools import cmp_to_key

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, REPO_ROOT)
import main as engine


def run_engine(output_path):
    """Run main.py once in-process, writing to the given path.

    Returns the entry file's bytes. The run's printed table is
    captured and discarded; only the written file is checked here.
    """
    old_value = os.environ.get("OUTPUT_PATH")
    os.environ["OUTPUT_PATH"] = output_path
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            engine.main()
    finally:
        if old_value is None:
            os.environ.pop("OUTPUT_PATH", None)
        else:
            os.environ["OUTPUT_PATH"] = old_value
    with open(output_path, "rb") as fh:
        return fh.read()


class TestGate(unittest.TestCase):
    def test_output_is_single_valid_line(self):
        """The gate: UTF-8, 1-160 chars, not only whitespace, one line."""
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "entry.txt")
            raw = run_engine(path)
            text = raw.decode("utf-8")  # raises if not valid UTF-8
            lines = text.split("\n")
            self.assertEqual(lines[-1], "", "file must end with one newline")
            self.assertEqual(len(lines), 2, "exactly one line plus newline")
            entry = lines[0]
            self.assertTrue(1 <= len(entry) <= 160)
            self.assertTrue(entry.strip())
            self.assertEqual(entry, entry.strip())

    def test_deterministic_two_runs(self):
        """Two runs must produce byte-identical output: the grade
        runs the program twice and compares the manifests."""
        with tempfile.TemporaryDirectory() as tmp:
            first = run_engine(os.path.join(tmp, "a.txt"))
            second = run_engine(os.path.join(tmp, "b.txt"))
            self.assertEqual(first, second)

    def test_winner_is_the_brief_apology_line(self):
        """The selection must pick the brief-apology line: the
        tightest logic reversal in the lexicon."""
        with tempfile.TemporaryDirectory() as tmp:
            raw = run_engine(os.path.join(tmp, "entry.txt"))
            entry = raw.decode("utf-8").rstrip("\n")
            self.assertEqual(
                entry, "I asked the AI to be brief. It apologised in 400 words."
            )
            self.assertEqual(len(entry), 55)


class TestSelection(unittest.TestCase):
    def test_every_candidate_scores_all_criteria(self):
        """No candidate may silently miss a criterion score."""
        for cand in engine.LEXICON:
            self.assertEqual(set(cand["scores"]), set(engine.CRITERIA))
            for value in cand["scores"].values():
                self.assertIsInstance(value, int)
                self.assertTrue(0 <= value <= 5)

    def test_every_candidate_passes_the_gate(self):
        """Every line in the lexicon must be gate-valid on its own,
        so no candidate is a trap the scorer could pick by accident."""
        for cand in engine.LEXICON:
            engine.validate(cand["line"])

    def test_lexicon_has_enough_candidates(self):
        """The brief requires 20+ drafted candidates."""
        self.assertGreaterEqual(len(engine.LEXICON), 20)

    def test_no_candidate_targets_a_person(self):
        """The roast must land on the technology, never on a person:
        no candidate names or insults a person."""
        banned = ("stupid", "idiot", "dumb user", "lazy human")
        for cand in engine.LEXICON:
            lowered = cand["line"].lower()
            for word in banned:
                self.assertNotIn(word, lowered)

    def test_control_jokes_lose(self):
        """The recycled controls (cloud bill, printer) must rank
        below the winner -- the judge punishes the oldest jokes."""
        ranked = sorted(engine.LEXICON, key=cmp_to_key(engine.compare))
        winner = ranked[0]
        for cand in ranked:
            if "cloud bill" in cand["line"] or "printer" in cand["line"]:
                self.assertGreater(
                    sum(winner["scores"].values()),
                    sum(cand["scores"].values()),
                )

    def test_winner_has_the_highest_total(self):
        """The winner must not just win the lexicographic order --
        it must also hold the highest total score in the lexicon,
        so the pick is not an artefact of tie-breaking."""
        winner = engine.pick_best(list(engine.LEXICON))
        winner_total = sum(winner["scores"].values())
        for cand in engine.LEXICON:
            if cand is not winner:
                self.assertLessEqual(sum(cand["scores"].values()), winner_total)

    def test_compare_is_deterministic(self):
        """Sorting the lexicon twice gives the same order."""
        key = cmp_to_key(engine.compare)
        self.assertEqual(
            [c["line"] for c in sorted(engine.LEXICON, key=key)],
            [c["line"] for c in sorted(engine.LEXICON, key=key)],
        )

    def test_validate_rejects_bad_lines(self):
        with self.assertRaises(ValueError):
            engine.validate("")
        with self.assertRaises(ValueError):
            engine.validate("   ")
        with self.assertRaises(ValueError):
            engine.validate("two\nlines")
        with self.assertRaises(ValueError):
            engine.validate("x" * 161)
        with self.assertRaises(ValueError):
            engine.validate(" padded ")


if __name__ == "__main__":
    unittest.main()
