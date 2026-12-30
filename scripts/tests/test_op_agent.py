#!/usr/bin/env python3
"""Exercise op-agent with a throwaway keychain, a fake token and a fake op."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[2] / "dot_local/bin/executable_op-agent"
TOKEN = "ops_" + "Ab9-_" * 170
FAKE_OP = f'''#!{sys.executable}
import json, os, subprocess, sys
json.dump({{"args": sys.argv[1:], "token": os.environ.get("OP_SERVICE_ACCOUNT_TOKEN"),
           "others": sorted(k for k in os.environ if k in ("OP_ACCOUNT", "OP_CONNECT_HOST", "OP_CONNECT_TOKEN"))}},
          open(os.environ["SEEN"], "w"))
if sys.argv[1] == "read": print("value")
if sys.argv[1] == "run": sys.exit(subprocess.call(sys.argv[sys.argv.index("--") + 1:]))
'''


@unittest.skipUnless(sys.platform == "darwin", "uses the macOS keychain")
class OpAgentTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="test op-agent ")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.keychain = self.directory / "test.keychain"
        subprocess.run(["security", "create-keychain", "-p", "test", self.keychain], check=True)
        self.addCleanup(subprocess.run, ["security", "delete-keychain", self.keychain])
        op = self.directory / "op"
        op.write_text(FAKE_OP)
        op.chmod(0o700)
        self.seen = self.directory / "seen.json"
        self.environment = dict(os.environ, PATH=f"{self.directory}:/usr/bin:/bin", SEEN=str(self.seen),
                                OP_AGENT_KEYCHAIN=str(self.keychain), OP_ACCOUNT="owner",
                                OP_CONNECT_HOST="h", OP_CONNECT_TOKEN="t")

    def call(self, *args, text=None):
        return subprocess.run([str(HELPER), *args], env=self.environment, input=text, capture_output=True,
                              text=True, timeout=20, start_new_session=True)

    def store(self):
        result = self.call("setup", text=TOKEN + "\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(TOKEN, result.stdout + result.stderr)

    def test_run_gives_the_token_to_op_but_not_to_the_command(self):
        self.store()
        result = self.call("run", "--env-file", "a b.env", "--", "/bin/sh", "-c",
                           'echo "[${OP_SERVICE_ACCOUNT_TOKEN-none}]" "$1"; exit 3', "sh", "x y")
        self.assertEqual((result.returncode, result.stdout), (3, "[none] x y\n"))
        seen = json.loads(self.seen.read_text())
        self.assertEqual((seen["token"], seen["others"]), (TOKEN, []))
        self.assertEqual(seen["args"][:4], ["run", "--env-file", "a b.env", "--"])

    def test_read(self):
        self.store()
        self.assertEqual(self.call("read", "op://v/i/f").stdout, "value\n")
        self.assertEqual(self.call("read", "not-a-reference").returncode, 64)

    def test_without_a_token_op_is_never_called(self):
        result = self.call("read", "op://v/i/f")
        self.assertEqual(result.returncode, 69)
        self.assertNotIn("op://", result.stderr)
        self.assertFalse(self.seen.exists(), "must not fall back to the owner's account")

    def test_setup_refuses_other_input_and_keeps_the_old_token(self):
        self.store()
        for bad in ("", "hello", 'ops_a" -A "', "ops_a\nops_b"):
            self.assertEqual(self.call("setup", text=bad).returncode, 65, bad)
        self.call("read", "op://v/i/f")
        self.assertEqual(json.loads(self.seen.read_text())["token"], TOKEN)

    def test_setup_replaces_the_token(self):
        self.store()
        self.assertEqual(self.call("setup", text="ops_new").returncode, 0)
        self.call("read", "op://v/i/f")
        self.assertEqual(json.loads(self.seen.read_text())["token"], "ops_new")


if __name__ == "__main__":
    unittest.main()
