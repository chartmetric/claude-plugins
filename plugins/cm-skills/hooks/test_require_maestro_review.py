"""Run with: python3 plugins/cm-skills/hooks/test_require_maestro_review.py"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("require-maestro-review.py")
BLOCK, ALLOW = 2, 0

REMOTES = {
    "cm": "https://github.com/chartmetric/cm-api.git",
    "with space/cm": "https://github.com/chartmetric/cm-api.git",
    "cm-alias": "git@github-work:chartmetric/cm-api.git",
    "cm-ssh": "ssh://git@ssh.github.com:443/chartmetric/cm-api.git",
    "personal": "git@github.com:someone/blog.git",
    "local-remote": "/srv/git/blog.git",
}

# (expected, folder the command runs in, command). {root} is the folder holding the clones.
CASES = [
    # The folder's remotes name the repo.
    (BLOCK, "cm", "gh pr review 5 --approve"),
    (BLOCK, "cm", "gh pr merge 5 --squash"),
    (BLOCK, "cm-alias", "gh pr review 5 --approve"),
    (BLOCK, "cm-ssh", "gh pr review 5 --approve"),
    (ALLOW, "personal", "gh pr review 5 --approve"),
    (ALLOW, "personal", "gh pr merge 5 --squash"),
    # The command names the repo.
    (BLOCK, "personal", "gh pr review 5 --approve -R chartmetric/x"),
    (BLOCK, "personal", "gh pr review 5 -Rchartmetric/x --approve"),
    (BLOCK, "personal", "gh pr review 5 --approve --repo=github.com/Chartmetric/x"),
    (BLOCK, "personal", 'gh pr review 5 --approve --repo "chartmetric/x"'),
    (BLOCK, "personal", "GH_REPO=chartmetric/x gh pr review 5 --approve"),
    (BLOCK, "personal", "gh pr merge https://github.com/chartmetric/x/pull/5"),
    (BLOCK, "personal", "gh api -X PUT repos/chartmetric/x/pulls/5/merge"),
    (ALLOW, "plain", "gh pr review 5 --approve -R someone/blog"),
    (ALLOW, "personal", "gh api repos/someone/blog/pulls/5/reviews -f event=APPROVE"),
    # `gh api` fills {owner} from the folder.
    (BLOCK, "cm", "gh api repos/{owner}/{repo}/pulls/5/reviews -f event=APPROVE"),
    (ALLOW, "personal", "gh api repos/{owner}/{repo}/pulls/5/reviews -f event=APPROVE"),
    # A repo named elsewhere in the command does not hide the folder's repo.
    (BLOCK, "cm", 'gh pr review 5 --approve --body "same fix as https://github.com/facebook/react/pull/1"'),
    (BLOCK, "cm", "gh pr view 1 -R cli/cli; gh pr merge 5 --squash"),
    # Every folder the command enters counts.
    (BLOCK, "personal", "cd {root}/cm && gh pr review 5 --approve"),
    (BLOCK, "personal", 'cd "{root}/with space/cm" && gh pr review 5 --approve'),
    (BLOCK, "personal", "cd ~/cm && gh pr review 5 --approve"),
    (BLOCK, "personal", "cd $HOME/cm && gh pr review 5 --approve"),
    (BLOCK, "personal", "set -e\ncd {root}/cm\ngh pr review 5 --approve"),
    (BLOCK, "personal", "if true; then cd {root}/cm; gh pr review 5 --approve; fi"),
    (BLOCK, "personal", "pushd {root}/cm && gh pr review 5 --approve"),
    (BLOCK, "plain", "cd {root} && cd cm && gh pr review 5 --approve"),
    (BLOCK, "cm", "gh pr merge 5 --squash && cd {root}/personal"),
    (ALLOW, "plain", "cd {root} && cd personal && gh pr review 5 --approve"),
    (ALLOW, "plain", "cd ~/personal && gh pr review 5 --approve"),
    (ALLOW, "plain", 'cd "$HOME/personal" && gh pr review 5 --approve'),
    # A target that cannot be worked out is blocked.
    (BLOCK, "plain", "gh pr review 5 --approve"),
    (BLOCK, "local-remote", "gh pr review 5 --approve"),
    (BLOCK, "personal", "D={root}/cm; cd $D && gh pr review 5 --approve"),
    (BLOCK, "personal", "cd {root}/missing && gh pr review 5 --approve"),
    (BLOCK, "personal", 'cd "{root}/a\\"b" && gh pr review 5 --approve'),
    (BLOCK, "personal", "R=chartmetric/x; gh pr review 5 --approve -R $R"),
    (BLOCK, "personal", 'O=chartmetric; gh api -X PUT "repos/$O/x/pulls/5/merge"'),
    # Reads are never blocked.
    (ALLOW, "cm", "gh pr view 5"),
    (ALLOW, "cm", "gh api repos/chartmetric/x/pulls/5/reviews"),
    (ALLOW, "cm", "gh api -X GET repos/chartmetric/x/pulls/5/reviews"),
    (ALLOW, "plain", "cd $D && gh pr diff 5"),
]


class RequireMaestroReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name)
        (cls.root / "plain").mkdir()
        for name, url in REMOTES.items():
            subprocess.run(["git", "init", "-q", cls.root / name], check=True)
            subprocess.run(["git", "-C", cls.root / name, "remote", "add", "origin", url], check=True)

    def run_hook(self, folder, command, **env):
        base = {k: v for k, v in os.environ.items() if k != "GH_REPO"}
        payload = {
            "cwd": str(self.root / folder),
            "tool_input": {"command": command.replace("{root}", str(self.root))},
        }
        return subprocess.run(
            [sys.executable, HOOK],
            input=json.dumps(payload), capture_output=True, text=True,
            env={**base, "HOME": str(self.root), **env},
        ).returncode

    def test_commands(self):
        for expected, folder, command in CASES:
            with self.subTest(folder=folder, command=command):
                self.assertEqual(self.run_hook(folder, command), expected)

    def test_gh_repo_from_the_environment(self):
        command = "gh pr review 5 --approve"
        self.assertEqual(self.run_hook("personal", command, GH_REPO="chartmetric/x"), BLOCK)
        self.assertEqual(self.run_hook("plain", command, GH_REPO="someone/blog"), ALLOW)


if __name__ == "__main__":
    unittest.main()
