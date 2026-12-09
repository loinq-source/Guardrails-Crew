import subprocess, tempfile, unittest
from pathlib import Path

from crewhub.hub import Hub
from crewhub.team import Team


def repo():
    d = Path(tempfile.mkdtemp())
    for c in (["init", "-q", "-b", "main"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "i"]):
        subprocess.run(["git", *c], cwd=d, check=True)
    return d


class HubRules(unittest.TestCase):
    def test_only_leader_speaks_to_human(self):
        h = Hub("dev", ["backend", "qa"])
        with self.assertRaises(ValueError):
            h.post("backend", "human", "x")
        h.post("leader", "human", "x", "report")
        with self.assertRaises(ValueError):
            h.post("backend", "ghost", "x")


class TeamFlow(unittest.TestCase):
    def test_report_commits_and_reaches_leader(self):
        t = Team(repo(), "dev", "http://127.0.0.1:1", claude_bin="true")
        got = []
        t.hub.sink["leader"] = lambda frm, kind, text: got.append((frm, kind, text))
        (t.members["backend"].cwd / "a.txt").write_text("hi")
        self.assertIn("đã gửi", t.tool("backend", "report", {"text": "xong"}))
        self.assertEqual(got[0][:2], ("backend", "report"))
        self.assertIn("a.txt", got[0][2])
        self.assertIn("đã gộp", t.tool("leader", "merge_member", {"role": "backend"}))
        self.assertTrue((t.members["leader"].cwd / "a.txt").exists())
        self.assertIn("chỉ leader", t.tool("backend", "merge_member", {"role": "qa"}))
        t.stop()


if __name__ == "__main__":
    unittest.main()
