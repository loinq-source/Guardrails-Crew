import os
import tempfile
import unittest
from pathlib import Path

from monitor import __main__ as cli

ROOT = Path(cli.__file__).resolve().parent.parent


class PickProject(unittest.TestCase):
    def setUp(self):
        self.cwd, self.home = os.getcwd(), tempfile.mkdtemp()
        os.environ["CREWHUB_HOME"] = self.home

    def tearDown(self):
        os.chdir(self.cwd)
        os.environ.pop("CREWHUB_HOME", None)

    def test_given_project_wins(self):
        self.assertEqual(cli.pick_project(self.home), Path(self.home).resolve())

    def test_ordinary_dir_is_used_as_is(self):
        os.chdir(self.home)
        self.assertEqual(cli.pick_project(None), Path(self.home).resolve())

    def test_tool_dir_uses_last_project_or_refuses(self):
        os.chdir(ROOT)
        with self.assertRaises(SystemExit):
            cli.pick_project(None)
        proj = tempfile.mkdtemp()
        cli.last_file().write_text(proj)
        self.assertEqual(cli.pick_project(None), Path(proj).resolve())

    def test_inside_old_worktree_returns_to_real_project(self):
        inner = Path(self.home) / ".crewhub" / "worktrees" / "r" / "leader" / "work"
        inner.mkdir(parents=True)
        self.assertEqual(cli.pick_project(str(inner)), Path(self.home).resolve())


class DirectMode(unittest.TestCase):
    def test_members_work_in_project_dir_without_git(self):
        from monitor.team import Team
        proj = Path(tempfile.mkdtemp()).resolve()
        t = Team(proj, "dev", "http://127.0.0.1:1", claude_bin="true", isolate=False)
        self.assertTrue(all(m.cwd == proj and m.branch == "" for m in t.members.values()))
        self.assertIn("không cần gộp", t.tool("leader", "merge_member", {"role": "backend"}))
        self.assertFalse((proj / ".crewhub" / "worktrees").exists())
        t.stop()


if __name__ == "__main__":
    unittest.main()
