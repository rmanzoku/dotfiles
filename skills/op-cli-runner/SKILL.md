---
name: op-cli-runner
description: "Run 1Password CLI (`op`) and `opmaterialize` through one direct, observable subprocess path with bounded timeouts, redacted metadata, and failure classification. Use when executing `op` or `opmaterialize`, restoring 1Password-backed files, or debugging `account is not signed in`, `promptError`, or authorization timeouts without silent hangs or fallback paths."
---

# OP CLI Runner

Use this skill for the execution mechanics of 1Password CLI commands. Keep higher-level secret workflows in their owning skill, for example `$onepassword-secret-materialize` for `Secrets Manifest` and file restore policy.

## Core Rule

Run `op` through one direct wrapper path and let failures remain visible. Do not add Terminal, AppleScript, GUI, or shell-session fallback paths inside this skill; they obscure the real failure mode.

If the wrapper classifies a failure as `auth_required`, `prompt_error`, `authorization_dismissed`, `auth_timeout`, `signin_unverified`, or `timeout`, stop and report it from `summary.json`. For `auth_transient`, re-run the original command once (see Direct Execution). Classify from `summary.json.failure_kind`, not from the raw message text.

## Safety

- Do not print secret values.
- Do not run `op read`, `op item get --reveal`, or commands expected to write secret values to stdout. The wrapper rejects known stdout-secret forms before execution.
- For 1Password Environments, do not use `--reveal` on any `op environment secret` subcommand, `op environment read`, or `--value` (it exposes the value in process arguments). The wrapper rejects all three. Values of secrets stored as non-concealed print even without `--reveal`, so keep every sensitive entry concealed. To use the secrets, pass them to the target process with `op run --environment <id> -- <command>` (op 2.41.0 or later); to register one, have the human enter it in the 1Password app.
- Prefer commands that write secrets directly to files, such as `op document get --out-file ...`, or workflows like `opmaterialize` that avoid printing secret contents.
- Treat `op://...` references as sensitive operational material. The wrapper redacts them from metadata, but avoid passing them through command lines when a file or env-file handoff is available.
- The wrapper rejects `--output-dir` outside the command `--cwd` repository's `.context/` directory.

## Wrapper

Use the bundled wrapper instead of raw `op` for non-trivial work:

```bash
python3 skills/op-cli-runner/scripts/run_op_cli.py \
  --output-dir .context/<task>/op \
  --cwd /path/to/repo \
  -- opmaterialize diff
```

The wrapper writes:

- `command.redacted.json`: command arguments with `op://...` references redacted
- `run.log`: timestamped runner log and redacted subprocess output
- `summary.json`: mode, cwd, command metadata, exit code, elapsed time, and failure classification

Relative `--output-dir` values are resolved under `--cwd`, so `--cwd /repo --output-dir .context/task/op` writes to `/repo/.context/task/op`.

## Fake Validation Pattern

When testing this skill without live 1Password, set `--cwd` explicitly and treat `.context/<task>/` as relative to that `--cwd`. Prefer inline fake commands such as `sh -c 'echo account is not signed in >&2; exit 1'`; if a helper script is necessary, put it under `.context/<task>/helpers/`.

Treat a non-zero wrapper exit as a successful test when `summary.json.failure_kind` matches the expected failure. Use non-real dummy `op://...` values only when testing redaction or rejection, and do not save raw unsafe literals in helpers or scan artifacts. Build unsafe-looking test output from fragments when needed. Scan wrapper-generated artifacts such as `summary.json`, `command.redacted.json`, and `run.log`; save only scan exit code, counts, booleans, and redacted or empty output.

For rejection tests, passing a blocked `op` command to the wrapper is allowed because the wrapper rejects it before subprocess execution; report it as "not executed" rather than as a live `op` call. For guard/redaction validation, scan the whole `.context/<task>/` validation area, including externally captured guard stderr/stdout and wrapper artifacts, but never persist raw match lines containing unsafe literals.

## Direct Execution

Use the wrapper for direct execution:

```bash
python3 skills/op-cli-runner/scripts/run_op_cli.py \
  --output-dir .context/<task>/op-whoami \
  -- op whoami --account my.1password.com
```

If the wrapper returns `auth_required`, `prompt_error`, `authorization_dismissed`, `auth_timeout`, or `timeout`, do not retry the same command repeatedly. Preserve the artifacts and fix the underlying 1Password CLI/session/app-integration issue outside this skill. `auth_transient` is the exception: the wrapper already confirmed the session is usable, so re-running the original command once is the correct response rather than troubleshooting authentication.

When the command is `op signin`, the wrapper verifies success with `op whoami --account <account>`. Treat `op signin` exit 0 as insufficient unless `whoami` confirms the session.

## Restore Pattern

For 1Password-backed dotfiles:

1. Use `$onepassword-secret-materialize` for restore policy.
2. Use this skill's wrapper for execution:

   ```bash
   python3 skills/op-cli-runner/scripts/run_op_cli.py \
     --output-dir .context/<task>/op-diff \
     --cwd "$(chezmoi source-path)" \
     --timeout-seconds 900 \
     -- opmaterialize diff
   ```

3. If `diff` exits `1`, that means missing or changed files exist. Run restore:

   ```bash
   python3 skills/op-cli-runner/scripts/run_op_cli.py \
     --output-dir .context/<task>/op-restore \
     --cwd "$(chezmoi source-path)" \
     --timeout-seconds 900 \
     -- opmaterialize restore
   ```

4. For conflict confirmation and post-restore steps (`chezmoi apply`, drift checks), follow the Restore section of `$onepassword-secret-materialize`; it owns restore policy.

## Wrapper Availability

Treat a missing `opmaterialize` wrapper separately from 1Password authentication failures. If `opmaterialize` is not found or exits 127 before contacting 1Password, use the bundled script from the installed `$onepassword-secret-materialize` skill; its path and usage conditions are defined in that skill's bundled-script sections.

Use this only for wrapper availability. Do not use it as an authentication fallback.

## Authorization Prompts and Human Wait Time

Every `op` call may raise a 1Password authorization prompt that a human must approve with biometrics or a password. Plan the work around that cost, because an unattended prompt becomes `auth_timeout` and takes the whole command with it.

On macOS/Linux, desktop-app authorization belongs to an account and terminal session and extends to child shells in that terminal. It expires after 10 minutes without CLI activity, after 12 hours at the latest, or when the app locks. Locking the Mac (display off, lid closed, screen lock) locks the 1Password app with it and revokes every authorization at once: a prompt requested while the display is off fails immediately with `prompt_error`, and prompts after that wait for the CLI's roughly 60-second authorization timeout. A new terminal needs fresh authorization. See [1Password's authorization model](https://www.1password.dev/cli/app-integration-security).

Before starting related OP operations, plan to run the existing wrapper calls in one PTY-backed tool invocation, or reuse the same still-running terminal session through the host's session handle. Creating a new PTY for each call does not preserve authorization. Neither do separate agent tool calls without a PTY: measured 2026-12-03 on macOS, stable op 2.43.0 raised Touch ID on each of 4 separate Claude Code Bash calls, while 3 `op` calls inside one Bash call raised it once. The [2.40.0-beta.02 notes](https://app-updates.agilebits.com/product_history/CLI2) claim shared authorization for coding agents, but no stable release notes through 2.43.0 list that fix; re-measure when one does. This is the primary execution plan, not a different path to try after an authentication failure.

- Group known operations into one contiguous stretch in that terminal. If a script is needed, put it in the task's `.context/` and call the existing wrapper for each operation with its own output directory; stop on unexpected failure. Preserve existing result-dependent decisions such as diff before an authorized restore.
- The wrapper inherits its caller's session. Do not detach OP children with `setsid()` / `start_new_session=True`. A helper that needs group-based timeout cleanup can create a separate process group while keeping the session, as the AWS credential helper does.
- If the host cannot retain a terminal, state that approval reuse across calls is unavailable; do not add a background daemon, GUI/Terminal fallback, or periodic calls just to keep authorization alive. No session token or credential cache is introduced by this workflow.
- Say that a prompt is coming before starting, and roughly how many to expect. A prompt nobody is watching is a failed prompt.
- Set `--timeout-seconds` for a human who may be away from the keyboard, not for the command's own runtime. The default is 300.
- After inactivity, a new terminal, or an app lock, expect another approval; do not infer a broken setup from that alone. Verified 2026-09-14: a 30-second polling loop kept authorization alive for 14 minutes, then failed within one second of `Display is turned off` in `pmset -g log`, and recovered on the next approval after the display came back.
- For a job that runs longer than 10 minutes (an RDS upgrade, a long wait loop), either keep the screen unlocked until it finishes or design the loop to survive the operator's absence: treat `prompt_error` as an immediate failure, keep retrying for longer than a plausible absence, and remember that the remote operation itself continues while the loop cannot observe it.
- `op whoami` checks an already authenticated account and can return `account is not signed in` without prompting. For an authorized metadata-only app-integration check, use `op vault list --account <account>`; do not use `whoami` as an authentication warm-up.

## AWS Jobs: One Authorization Per Job

A job that calls AWS for hours cannot rely on the desktop-app authorization: it ends with inactivity, at 12 hours, or whenever the Mac is locked. Instead, spend the single approval on an STS session and run the job on that:

```bash
bash skills/op-cli-runner/scripts/with_aws_session.sh --profile <aws-profile> --duration 14400 -- bash job.sh
```

- The wrapper calls `aws --profile <aws-profile> sts get-session-token` once (one 1Password prompt), exports the temporary credentials and `AWS_PROFILE` to its own process tree, runs the command, and lets everything vanish with the process. Nothing is written to disk, no daemon is started, and `credential_process` is not consulted again. This is a job-scoped session, not a credential cache.
- `--duration` is 900..129600 seconds (IAM user limit is 36 hours); the default is 14400 (4 hours). Choose the job's length, not the maximum.
- The command must use `AWS_PROFILE`, never `aws --profile`: an explicit `--profile` makes the AWS CLI ignore environment credentials and prompt again on every call. The wrapper refuses a command line containing `--profile`.
- Say before starting that exactly one prompt is coming. After `session ready` the operator may leave and the screen may lock.
- Trade-off: for the session length the temporary credentials are visible as environment variables of the job's processes to the same user. Use the wrapper only for jobs that need it and keep the duration short. Source-IP guardrails on the IAM user still apply to these credentials.
- When the IAM user's policy denies by source IP, route through the required egress before any AWS call. The symptom is misleading: read-only calls fail with `explicit deny in an identity-based policy` while `sts get-caller-identity` still succeeds, so check the egress before concluding that the policy forbids the action. The dotfiles owner's exit-node procedure is in `docs/aws-agent-access.md` of the dotfiles repository.
- Temporary credentials from `sts get-session-token` cannot call IAM or STS APIs (`InvalidClientTokenId`) unless the session was created with MFA; run IAM reads with the profile's own credentials instead.
- The wrapper refuses to nest (`AWS_SESSION_TOKEN` already set) so a second approval is never spent by accident.

## Static-Key Providers: One Authorization Per Job

Some providers issue only a long-lived API key, with no `sts get-session-token` equivalent. There is nothing to exchange the approval for, so keep the whole job inside a single `op run` and let the desktop-app authorization cache cover it (per terminal session, 10 minutes idle, 12 hours maximum, revoked by screen lock).

```bash
op run --env-file <env-file-with-op-reference> -- bash job.sh   # one approval for the whole script
```

- Splitting the work into several `op run` invocations spends one approval each time the cache has expired. Measured 2026-09-21: the first `op run` waited 59.8 s for the approval, the next one finished in 2.1 s.
- Trade-off: unlike the AWS wrapper, the value in the environment is the long-lived key itself. Keep those jobs short, never echo the variable, and never write it to disk.
- `op plugin` supports some CLIs, but a plugin stores its own config and still prompts per command; an env file holding only an `op://` reference keeps the key in 1Password only.
- The dotfiles owner's Vultr wrapper (`with-vultr`, exit-node routing, IPv4-only allowlist) is documented in `docs/tailscale-remote-access.md` of the dotfiles repository.

## Failure Handling

Classify failures from `summary.json.failure_kind`:

- `auth_required`: CLI is not signed in for the selected account, and a read-only probe confirmed the session is unusable.
- `auth_transient`: the command reported "account is not signed in", but a read-only `op whoami` probe right afterwards succeeded, so the session is in fact usable. Observed immediately after `op signin`, where the signed-in state takes a moment to propagate. Re-run the original command rather than troubleshooting authentication. The wrapper never re-runs it for you, because re-running a write would not be safe.
- `differences_found`: `opmaterialize diff` exited `1` because it found differences. This is a result, not a failure — `diff(1)` uses the same convention. Read the `changed:` / `unchanged:` lines in `run.log` for the detail.
- `prompt_error`: 1Password app integration prompt could not be displayed or completed from the current process.
- `authorization_dismissed`: the auth prompt was dismissed or not completed.
- `auth_timeout`: the auth prompt did not complete before 1Password CLI timed out.
- `signin_unverified`: `op signin` exited without error, but `op whoami` did not confirm a usable session.
- `timeout`: command exceeded the wrapper timeout.
- `rejected_secret_stdout`: command was not executed because it is known to print secret values to stdout or expose them in process arguments.
- `command_failed`: command exited non-zero without a known auth signature.
- exit 127 from `opmaterialize`: wrapper missing or not on `PATH`; check wrapper availability before auth troubleshooting.
- output-dir guard failure: wrapper exits `2` before creating `summary.json`; correct `--output-dir` to live under `<cwd>/.context/` and rerun, or capture stderr/exit externally when testing the guard itself.

For recurring `prompt_error`, `auth_timeout`, or silent waits, do not add another fallback inside this skill. Report the failure and update the environment, 1Password app integration, or caller workflow so the direct command can succeed or fail deterministically.

## Validation

After changing this skill, run:

```bash
python3 skills/op-cli-runner/scripts/run_op_cli.py --help
python3 -m py_compile skills/op-cli-runner/scripts/run_op_cli.py
bash -n skills/op-cli-runner/scripts/with_aws_session.sh
scripts/skill-quick-validate skills/op-cli-runner
```
