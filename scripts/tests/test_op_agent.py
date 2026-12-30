#!/usr/bin/env python3
"""Exercise op-agent with a throwaway keychain, fake tokens and a fake op."""

import json
import os
from pathlib import Path
import pty
import subprocess
import sys
import tempfile
import unittest


HELPER = Path(__file__).resolve().parents[2] / "dot_local/bin/executable_op-agent"
A, B, C, D = "a.1password.com", "b.1password.com", "c.1password.com", "d.1password.com"
FAKE_OP = f'''#!{sys.executable}
import json, os, subprocess, sys
args, token = sys.argv[1:], os.environ.get("OP_SERVICE_ACCOUNT_TOKEN")
with open(os.environ["SEEN"], "a") as f:
    f.write(json.dumps({{"args": args, "token": token, "others": sorted(k for k in os.environ if k in ("OP_ACCOUNT", "OP_CONNECT_HOST", "OP_CONNECT_TOKEN"))}}) + "\\n")
account = args[args.index("--account") + 1] if "--account" in args and args[0] != "run" else None
own = {{"{A}": ["Private", "Agent Vault (One)", "Agent Vault (Two)"], "{B}": ["Agent Vault"], "{C}": ["Private"], "{D}": None}}
if args[:2] == ["account", "list"]: print(json.dumps([{{"url": u}} for u in own]))
elif args[:2] == ["vault", "list"]:
    names = [n for n in own[account] or []] if account else json.loads(bytes.fromhex(token.split("_")[1]))
    if account and own[account] is None: sys.exit("authorization timeout")
    print(json.dumps([{{"name": n}} for n in names]))
elif args[:2] == ["service-account", "create"]:
    if int(args[args.index("--expires-in") + 1].rstrip("d")) >= 90: sys.exit("must be set to less than 2160 hours (90 days)")
    if account == os.environ.get("REFUSE"): sys.exit("not allowed")
    names = [args[i + 1].rsplit(":", 1)[0] for i, a in enumerate(args) if a == "--vault"]
    print("ops_" + json.dumps(names).encode().hex() + "_" + "Ab9-" * 200)
elif args[0] == "read": print("value")
elif args[0] == "run": sys.exit(subprocess.call(args[args.index("--") + 1:]))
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
        self.log = self.directory / "seen.jsonl"
        self.environment = dict(os.environ, PATH=f"{self.directory}:/usr/bin:/bin", SEEN=str(self.log),
                                OP_AGENT_KEYCHAIN=str(self.keychain), OP_ACCOUNT="owner", OP_SERVICE_ACCOUNT_TOKEN="ops_other",
                                OP_CONNECT_HOST="h", OP_CONNECT_TOKEN="t")

    def call(self, *args, answer=None):
        """answer: typed in a terminal; None means no terminal"""
        master, slave = pty.openpty() if answer is not None else (None, subprocess.DEVNULL)
        if answer is not None:
            os.write(master, answer.encode() + b"\n")
        try:
            result = subprocess.run([sys.executable, str(HELPER), *args], env=self.environment, stdin=slave, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True, timeout=30, start_new_session=True)
        finally:
            if answer is not None:
                os.close(master)
                os.close(slave)
        self.assertNotIn("Ab9-Ab9-", result.stdout + result.stderr, "a token must never be shown")
        return result

    def seen(self, *start):
        calls = [json.loads(x) for x in self.log.read_text().splitlines()] if self.log.exists() else []
        return [c for c in calls if c["args"][:len(start)] == list(start)]

    def test_setup_covers_every_organization_and_reports_the_rest(self):
        result = self.call("setup", answer="y")
        self.assertEqual(result.returncode, 1, "one organization could not be listed")
        for text in (f"o {A}: ready", f"o {B}: ready", f"{C}: no vault", f"{D}: SKIPPED"):
            self.assertIn(text, result.stdout)
        made = self.seen("service-account", "create")
        self.assertEqual([c["args"][c["args"].index("--account") + 1] for c in made], [A, B])
        granted = [x for x in made[0]["args"] if x.endswith(":read_items")]
        self.assertEqual(granted, ["Agent Vault (One):read_items", "Agent Vault (Two):read_items"])
        self.assertTrue(all(c["token"] is None and not c["others"] for c in made))
        checked = self.call("check", "--account", A, "--account", B)
        self.assertEqual((checked.returncode, checked.stdout), (0, f"{A}: Agent Vault (One), Agent Vault (Two)\n{B}: Agent Vault\n"))
        self.call("setup", "--account", A, answer="y")
        self.assertEqual(len(self.seen("service-account", "create")), 2, "an existing token is kept")
        self.assertEqual(self.call("setup", "--account", A, "--renew", answer="y").returncode, 0)
        self.assertEqual(len(self.seen("service-account", "create")), 3)

    def test_nothing_is_created_without_a_yes_from_a_terminal(self):
        self.assertEqual(self.call("setup").returncode, 64)
        self.assertIn("Nothing was created", self.call("setup", "--account", A, answer="n").stdout)
        self.assertEqual(self.call("setup", "--account", "other.1password.com", answer="y").returncode, 64)
        self.assertEqual(self.seen("service-account", "create"), [])

    def test_one_refusal_does_not_stop_the_others(self):
        self.environment["REFUSE"] = A
        result = self.call("setup", "--account", A, "--account", B, answer="y")
        self.assertEqual(result.returncode, 1)
        self.assertIn(f"x {A}: not created: not allowed", result.stdout)
        self.assertIn(f"o {B}: ready", result.stdout)

    def test_run_gives_the_token_to_op_but_not_to_the_command(self):
        self.call("setup", "--account", B, answer="y")
        result = self.call("run", "--account", B, "--env-file", "a b.env", "--", "/bin/sh", "-c",
                           'echo "[${OP_SERVICE_ACCOUNT_TOKEN-none}]" "$1"; exit 3', "sh", "--account")
        self.assertEqual((result.returncode, result.stdout), (3, "[none] --account\n"))
        call = self.seen("run")[0]
        self.assertTrue(call["token"].startswith("ops_") and call["token"] != "ops_other")
        self.assertEqual((call["others"], call["args"][:4]), ([], ["run", "--env-file", "a b.env", "--"]))

    def test_read_uses_only_the_named_organization(self):
        self.call("setup", "--account", B, answer="y")
        self.assertEqual(self.call("read", "--account", B, "op://v/i/f").stdout, "value\n")
        self.assertEqual(self.call("read", "--account", B, "no-reference").returncode, 2)
        self.assertEqual(self.call("read", "op://v/i/f").returncode, 2, "the organization must be named")
        other = self.call("read", "--account", A, "op://v/i/f")
        self.assertEqual(other.returncode, 69)
        self.assertNotIn("op://", other.stderr)
        self.assertEqual(len(self.seen("read")), 1, "must not fall back to another identity")


if __name__ == "__main__":
    unittest.main()
