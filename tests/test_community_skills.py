"""Skill cộng đồng chép vào repo phải khớp bản ghim: có PROVENANCE, SHA-256 đúng, chỉ file văn bản."""
import hashlib
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "dev"))
from community_skills import COMMUNITY_SKILLS  # noqa: E402

VENDOR = ROOT / "vendor" / "community"
TEXT = {".md", ".txt", ".json"}


class CommunitySkillsTest(unittest.TestCase):
    def test_every_mapped_skill_is_vendored_with_provenance(self):
        names = {s for v in COMMUNITY_SKILLS.values() for s in v}
        self.assertEqual(names, {p.name for p in VENDOR.iterdir() if p.is_dir()})
        for n in names:
            text = (VENDOR / n / "PROVENANCE.md").read_text()
            with self.subTest(skill=n):
                self.assertRegex(text, r"Commit ghim: `[0-9a-f]{40}`")
                self.assertIn("Giấy phép:", text)
                self.assertTrue((VENDOR / n / "SKILL.md").exists())

    def test_hashes_match_and_only_text_files(self):
        for d in VENDOR.iterdir():
            hashes = dict(reversed(m.groups()) for m in re.finditer(r"^([0-9a-f]{64})  (.+)$", (d / "PROVENANCE.md").read_text(), re.M))
            files = {p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() and p.name != "PROVENANCE.md"}
            with self.subTest(skill=d.name):
                self.assertEqual(files, set(hashes))
                for rel, h in hashes.items():
                    self.assertEqual(hashlib.sha256((d / rel).read_bytes()).hexdigest(), h, rel)
                    self.assertIn(Path(rel).suffix, TEXT, f"{rel}: chỉ chép file văn bản")

    def test_plugin_copies_match_vendor(self):
        for role, names in COMMUNITY_SKILLS.items():
            for n in names:
                for f in (VENDOR / n).rglob("*"):
                    if f.is_file():
                        copy = ROOT / "plugins" / f"role-{role}" / "skills" / n / f.relative_to(VENDOR / n)
                        with self.subTest(copy=str(copy)):
                            self.assertEqual(copy.read_bytes(), f.read_bytes())


if __name__ == "__main__":
    unittest.main()
