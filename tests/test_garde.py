import json
import os
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(__file__), "..", ".claude", "hooks", "garde.py")


class GardeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, *args], check=True)

    def run_hook(self, payload):
        env = {**os.environ, "CLAUDE_PROJECT_DIR": self.root}
        return subprocess.run([sys.executable, HOOK], input=payload, env=env, capture_output=True, text=True).returncode

    def bash(self, command):
        return self.run_hook(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}}))

    def tool(self, name, path):
        return self.run_hook(json.dumps({"tool_name": name, "tool_input": {"file_path": path}}))

    def test_refused_commands(self):
        for command in (
            "git push origin main",
            "git push origin HEAD:main",
            "git push origin agent/x:refs/heads/main",
            "git push",
            "cd app && git push origin main",
            "echo ok\ngit push origin main",
            "bash -c 'git push origin main'",
            "git -c user.name=x push origin main",
            "git push --force origin agent/x",
            "git push origin +agent/x",
            "git commit --no-verify -m x",
            "gh pr merge 3 --squash",
            "gh api -X PUT repos/o/r/pulls/3/merge",
            'GH_TOKEN="$(node scripts/jeton-github.mjs)" gh pr merge 3',
            "cat .env",
            "cat config/.env.production",
            "echo x > .github/workflows/verifier.yml",
            "sed -i s/a/b/ CLAUDE.md",
            "rm -rf .claude",
        ):
            with self.subTest(command):
                self.assertEqual(self.bash(command), 2)

    def test_allowed_commands(self):
        for command in (
            "git push -u origin agent/12-intention",
            "git commit -m 'Ne jamais faire git push origin main'",
            "gh pr create --title x --body-file /tmp/pr.md",
            'GH_TOKEN="$(node scripts/jeton-github.mjs)" gh pr create --fill',
            "git config credential.https://github.com.helper '!node scripts/jeton-github.mjs'",
            "gh pr view 3",
            "cat .env.example",
            "cat CLAUDE.md > /tmp/copie.md",
            "python3 scripts/verifier.py",
            "git log main..HEAD",
        ):
            with self.subTest(command):
                self.assertEqual(self.bash(command), 0)

    def test_push_without_target_uses_the_current_branch(self):
        self.git("checkout", "-q", "-b", "agent/12-intention")
        self.assertEqual(self.bash("git push"), 0)
        self.assertEqual(self.bash("git push -u origin HEAD"), 0)

    def test_files(self):
        self.assertEqual(self.tool("Read", ".env"), 2)
        self.assertEqual(self.tool("Edit", ".claude/settings.json"), 2)
        self.assertEqual(self.tool("Write", os.path.join(self.root, "CLAUDE.md")), 2)
        self.assertEqual(self.tool("Write", "changes/../.github/x.yml"), 2)
        self.assertEqual(self.tool("Read", "CLAUDE.md"), 0)
        self.assertEqual(self.tool("Write", "changes/0001-reassort-v1/intent.md"), 0)

    def test_a_broken_event_is_refused(self):
        self.assertEqual(self.run_hook("pas du json"), 2)


if __name__ == "__main__":
    unittest.main()
