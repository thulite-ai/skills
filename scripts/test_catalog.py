import json
from pathlib import Path
import unittest

from catalog import check_skill, check_table, validate

ROOT = Path(__file__).resolve().parents[1]
INFO = json.loads((ROOT / "releases.json").read_text())


class CatalogTest(unittest.TestCase):
    def test_checkout(self):
        validate(ROOT, INFO)

    def test_stale_readme(self):
        text = (ROOT / "README.md").read_text()
        with self.assertRaises(ValueError):
            check_table(text.replace("v" + INFO["versions"]["slipstone"], "v0.0.0"),
                        INFO["versions"], "README")

    def test_stale_examples(self):
        for name, token in [("redeye", "redeye-e-150m-"), ("slipstone", "--branch v"),
                            ("subreap", "--exit-mode thulite")]:
            text = (ROOT / "skills" / name / "SKILL.md").read_text()
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_skill(name, text.replace(token, token + "9." if name != "subreap" else ""),
                            INFO["versions"][name], INFO["redeye_kits"])


if __name__ == "__main__":
    unittest.main()
