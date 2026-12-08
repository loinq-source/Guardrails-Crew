"""Mọi skill tự viết phải có đủ mục chi tiết, không chứa secret, và file sinh ra khớp dữ liệu."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "dev"))

import skill_extras.nocode_a as na  # noqa: E402
import skill_extras.nocode_b as nb  # noqa: E402
import skill_extras.tech_a as ta  # noqa: E402
import skill_extras.tech_b as tb  # noqa: E402
from roles_data import ROLES  # noqa: E402
from roles_data_nocode import ROLES_NOCODE  # noqa: E402

EXTRAS = {**na.EXTRAS, **nb.EXTRAS, **ta.EXTRAS, **tb.EXTRAS}
OWN_SKILLS = {s[0] for r in {**ROLES, **ROLES_NOCODE}.values() for s in r["skills"]}
SECRET_RE = re.compile(r"AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|xox[bap]-[A-Za-z0-9-]{10,}"
                       r"|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}")
EMAIL_RE = re.compile(r"[\w.+-]+@(?!example\.(?:com|org)\b)[\w-]+\.[a-z]{2,}", re.I)


class SkillExtrasTest(unittest.TestCase):
    def test_every_own_skill_has_extras_and_no_orphans(self):
        self.assertEqual(set(EXTRAS), OWN_SKILLS)

    def test_required_fields(self):
        for name, x in EXTRAS.items():
            with self.subTest(skill=name):
                for key in ("inputs", "template", "checklist", "example", "pitfalls"):
                    self.assertTrue(x.get(key), f"{name} thiếu {key}")
                self.assertGreaterEqual(len(x["checklist"]), 5)
                self.assertGreaterEqual(len(x["pitfalls"]), 3)
                self.assertNotIn("```", x["template"] + x["example"], "dùng ~~~ cho khối code lồng")

    def test_rendered_file_has_sections_and_is_bounded(self):
        for name in OWN_SKILLS:
            paths = list((ROOT / "plugins").glob(f"role-*/skills/{name}/SKILL.md"))
            self.assertEqual(len(paths), 1, name)
            text = paths[0].read_text()
            with self.subTest(skill=name):
                for head in ("## Cần có trước khi bắt đầu", "## Các bước", "## Mẫu đầu ra",
                             "## Kiểm trước khi xong", "## Ví dụ", "## Lỗi thường gặp"):
                    self.assertIn(head, text)
                self.assertLess(len(text.encode()), 7000)

    def test_no_secrets_or_real_emails(self):
        for name, x in EXTRAS.items():
            blob = "\n".join([x["template"], x["example"], *x["inputs"], *x["checklist"], *x["pitfalls"]])
            with self.subTest(skill=name):
                self.assertIsNone(SECRET_RE.search(blob))
                self.assertIsNone(EMAIL_RE.search(blob))


if __name__ == "__main__":
    unittest.main()
