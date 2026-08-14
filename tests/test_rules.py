"""Validates every rule in `rules/`.

This mirrors the parser the auditor uses at runtime. It is duplicated here on
purpose: rules are fetched from this repository per audit with no redeploy, so
an edit here reaches production without passing through the agent's own test
suite. Without this check, a malformed frontmatter block would first surface as
a failed audit.

Standard library only, so CI needs no dependency manifest and no install step.
"""

import json
import re
import unittest
from pathlib import Path

RULES_DIR = Path(__file__).resolve().parent.parent / "rules"

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", re.DOTALL)
VALID_ID = re.compile(r"\A[A-Z]{2,6}-\d{3}\Z")
SEVERITIES = ("critical", "high", "medium", "low")
REQUIRED_FIELDS = {"id", "title", "severity", "applies_to"}
REQUIRED_SECTIONS = ("## Requirement", "## How to check", "## Evidence required")


def parse_frontmatter(text):
    """Return (metadata, body), matching the runtime parser's rules."""
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError("missing or malformed '---' frontmatter block")

    meta = {}
    for line_no, line in enumerate(match.group(1).splitlines(), start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"line {line_no}: expected 'key: value'")
        key, _, value = line.partition(":")
        value = value.strip()
        if value.startswith(("[", "{")):
            try:
                value = json.loads(value)
            except ValueError:
                raise ValueError(f"line {line_no}: malformed JSON value: {value}") from None
        else:
            value = value.strip("\"'")
        meta[key.strip()] = value
    return meta, match.group(2).strip()


def rule_files():
    return sorted(RULES_DIR.glob("*.md"))


class TestRules(unittest.TestCase):
    def test_rules_directory_is_not_empty(self):
        self.assertTrue(RULES_DIR.is_dir(), "rules/ must exist")
        self.assertTrue(rule_files(), "rules/ must contain at least one .md file")

    def test_every_rule_is_valid(self):
        for path in rule_files():
            with self.subTest(rule=path.name):
                meta, body = parse_frontmatter(path.read_text())

                missing = REQUIRED_FIELDS - meta.keys()
                self.assertFalse(missing, f"frontmatter missing {sorted(missing)}")

                self.assertRegex(str(meta["id"]), VALID_ID, "id must look like 'SEC-001'")
                self.assertEqual(
                    meta["id"], path.stem, "filename must match the rule id"
                )
                self.assertTrue(str(meta["title"]).strip(), "title must not be empty")
                self.assertIn(str(meta["severity"]).lower(), SEVERITIES)

                applies_to = meta["applies_to"]
                self.assertIsInstance(applies_to, list, "applies_to must be a JSON list")
                self.assertTrue(applies_to, "applies_to must not be empty")
                for entry in applies_to:
                    self.assertIsInstance(entry, str)
                    self.assertTrue(entry.strip())

                for section in REQUIRED_SECTIONS:
                    self.assertIn(section, body, f"rule must have a '{section}' section")

                self.assertGreater(
                    len(body), 100, "a rule needs enough detail to be actionable"
                )

    def test_rule_ids_are_unique(self):
        ids = [parse_frontmatter(p.read_text())[0]["id"] for p in rule_files()]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        self.assertFalse(duplicates, f"duplicate rule ids: {duplicates}")

    def test_readme_lists_every_rule(self):
        """The README table is documentation people actually read; keep it honest."""
        readme = (RULES_DIR.parent / "README.md").read_text()
        for path in rule_files():
            with self.subTest(rule=path.name):
                self.assertIn(path.stem, readme, "rule is missing from the README table")


if __name__ == "__main__":
    unittest.main()
