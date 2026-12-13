---
title: "Skill Install Manifest"
updated_at: 2026-11-27
---

# Skill Install Manifest

新しいマシンで配布 skill を復元するときは、この一覧を正本として `gh skill install` を実行する。

当面は script を作らず、docs-only の install manifest として維持する。
将来 `gh` 側に manifest 機能が入ったら、そちらへ移行を検討する。

この manifest で管理する repo オリジナル skill と external skill は、Claude Code と Codex に同じ skill セット・同じ ref / version で配備する。
Codex `.system` skill、Claude / Codex の plugin 同梱 skill、各 host の組み込み skill は parity 対象外とする。

## Office / PDF plugins

Codex の標準文書 plugins は `documents@openai-primary-runtime`、`presentations@openai-primary-runtime`、`spreadsheets@openai-primary-runtime`、`pdf@openai-primary-runtime`。復元時は Codex の plugin 管理でこの4件の利用可否と enabled 状態を確認する。PowerPoint / Excel は標準 plugin に集約する。Word / PDF は選択の等価性が確認できるまで既存の docx / pdf 入口も維持する。

Claude Code の document-skills は Claude の plugin 管理に残す。Codex の user Skill ディレクトリへ pptx / xlsx の symlink を再導入しない。既存リンクを除去するときは標準 plugin の利用可否を先に確認し、リンク先を記録して symlink だけを外す。plugin 本体や cache は削除しない。

docx / pdf を新しいマシンで復元する場合は、Claude の plugin 管理が示すインストール済み document-skills の実在パスを確認して Codex の user Skill ディレクトリへリンクする。cache のバージョン付きパスをこの manifest に固定しない。この互換入口は、標準 plugin の Word 読取・PDF 編集の選択 probe が合格したときに再検討する。理由と検証条件は [ADR-0074](adr/0074-native-office-skill-discovery.md) を参照する。

## First-party publisher skills

repo root を install source にして実行する。

`claude-cli-runner` は Codex 専用として Codex にのみ install する(Claude 内の claude_code 解決は Self-Elision で外部 CLI を省けるため。ADR-0058 parity の明示的例外)。revisit: Claude Code 側で CLI 経由の Claude 呼び出しが必要になったとき、または ADR-0058 の parity 方針を見直すとき(期限なしの条件付き例外として維持)。

### Claude Code

```bash
gh skill install . skill-manager --from-local --agent claude-code --scope user
gh skill install . docs-evaluator --from-local --agent claude-code --scope user
gh skill install . grok-cli-runner --from-local --agent claude-code --scope user
gh skill install . agy-cli-runner --from-local --agent claude-code --scope user
gh skill install . instruction-cleaner --from-local --agent claude-code --scope user
gh skill install . code-evaluator --from-local --agent claude-code --scope user
gh skill install . opus-5-tuning --from-local --agent claude-code --scope user
gh skill install . fable-5-tuning --from-local --agent claude-code --scope user
gh skill install . gpt-6-3-astra-tuning --from-local --agent claude-code --scope user
gh skill install . gpt-6-2-tuning --from-local --agent claude-code --scope user
gh skill install . gpt-6-tuning --from-local --agent claude-code --scope user
gh skill install . codex-runner --from-local --agent claude-code --scope user
gh skill install . copilot-cli-runner --from-local --agent claude-code --scope user
gh skill install . agent-orchestration-evaluator --from-local --agent claude-code --scope user
gh skill install . ai-usage-coach --from-local --agent claude-code --scope user
gh skill install . soundcore-minutes --from-local --agent claude-code --scope user
gh skill install . meeting-transcribe --from-local --agent claude-code --scope user
gh skill install . ghq-repo-placement --from-local --agent claude-code --scope user
gh skill install . op-cli-runner --from-local --agent claude-code --scope user
gh skill install . onepassword-secret-materialize --from-local --agent claude-code --scope user
gh skill install . handoff --from-local --agent claude-code --scope user
gh skill install . git-branch-review --from-local --agent claude-code --scope user
gh skill install . dads-design --from-local --agent claude-code --scope user
gh skill install . gws-cli-runner --from-local --agent claude-code --scope user
```

### Codex

既存の `~/.codex/skills` 配備を更新するときは `--dir "$HOME/.codex/skills"` を指定する。現在の `gh skill` の Codex user-scope 既定先は `~/.agents/skills` であり、既存配備の更新と配置移行を混ぜない。

```bash
gh skill install . skill-manager --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . docs-evaluator --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . grok-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . agy-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . instruction-cleaner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . code-evaluator --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . opus-5-tuning --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . fable-5-tuning --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . gpt-6-3-astra-tuning --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . gpt-6-2-tuning --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . gpt-6-tuning --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . claude-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . codex-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . copilot-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . agent-orchestration-evaluator --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . ai-usage-coach --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . soundcore-minutes --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . meeting-transcribe --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . ghq-repo-placement --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . op-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . onepassword-secret-materialize --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . handoff --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . git-branch-review --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . dads-design --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
gh skill install . gws-cli-runner --from-local --agent codex --scope user --dir "$HOME/.codex/skills"
```

### install 後に追加手順が要る skill

`dads-design` は、デジタル庁デザインシステムの公式 Markdown ドキュメント一式を git 管理せず、共有キャッシュ `${XDG_DATA_HOME:-~/.local/share}/dads-design/` へ都度取得する（[ADR-0070](adr/0070-dads-docs-external-cache.md)）。新しいマシンでは install 後に一度実行する。両 agent は同じキャッシュを参照するので 1 回でよい。

```bash
python3 ~/.claude/skills/dads-design/scripts/dads-docs fetch
```

`meeting-transcribe` は、Apple 音声認識の実行ファイル・Python venv・話者分離モデルを git 管理せず、共有キャッシュ `~/.cache/meeting-transcribe/` に置く（[ADR-0083](adr/0083-move-meeting-transcribe-to-global-skill.md)）。新しいマシンでは install 後に一度実行する。両 agent は同じキャッシュを参照するので 1 回でよい。macOS 26 以降・Xcode・`ffmpeg` が要る。

```bash
bash ~/.claude/skills/meeting-transcribe/scripts/setup.sh
```

## Third-party external skills

third-party external skill はここへ追加で列挙する。

### `gws-*`

- upstream: [googleworkspace/cli `skills/`](https://github.com/googleworkspace/cli/tree/main/skills)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from upstream GitHub repository
- pin: `v0.22.5`
- reason: upstream provides official per-service gws skills; keep them external and do not vendor them into this repo
- scope: install only `gws-shared`, `gws-drive`, and `gws-drive-upload`
- prerequisite: `googleworkspace-cli` must be installed, currently managed by `Brewfile`
- update note: keep the skill pin aligned with the installed `googleworkspace-cli` version

#### Claude Code / Codex refresh

repo root で実行する。

```bash
skills=(
  gws-drive
  gws-drive-upload
  gws-shared
)

for agent in claude-code codex; do
  for skill in "${skills[@]}"; do
    dir=()
    [ "$agent" = codex ] && dir=(--dir "$HOME/.codex/skills")
    gh skill install googleworkspace/cli "$skill" --pin v0.22.5 --agent "$agent" --scope user --force "${dir[@]}"
  done
done
```

### `empirical-prompt-tuning`

- upstream: [mizchi/skills `empirical-prompt-tuning`](https://github.com/mizchi/skills/tree/main/empirical-prompt-tuning)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from upstream GitHub repository
- reason: upstream is now publisher-discoverable on GitHub, so direct external install is the standard path
- update note: refresh by reinstalling from `mizchi/skills` with `--force`

#### Claude Code / Codex refresh

repo root で実行する。

```bash
gh skill install mizchi/skills empirical-prompt-tuning --agent claude-code --scope user --force
gh skill install mizchi/skills empirical-prompt-tuning --agent codex --scope user --force --dir "$HOME/.codex/skills"
```

### `grill-me`

- upstream: [mattpocock/skills `grill-me`](https://github.com/mattpocock/skills/tree/main/grill-me)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from upstream GitHub repository
- reason: upstream is publisher-discoverable on GitHub, so direct external install is the standard path
- pin: `v1.3.1`（wrapper と本体を同じ release へ揃える）
- update note: inspect both skills with `gh skill preview mattpocock/skills <skill>` and refresh both agents to the same release
- dependency: v1.3.1 の `grill-me` は `grilling` を呼び出すため、同じ release の `grilling` も両 agent へ配備する

#### Claude Code / Codex install

repo root で実行する。

```bash
gh skill install mattpocock/skills grill-me --pin v1.3.1 --agent claude-code --scope user --force
gh skill install mattpocock/skills grill-me --pin v1.3.1 --agent codex --scope user --force --dir "$HOME/.codex/skills"
gh skill install mattpocock/skills grilling --pin v1.3.1 --agent claude-code --scope user --force
gh skill install mattpocock/skills grilling --pin v1.3.1 --agent codex --scope user --force --dir "$HOME/.codex/skills"
```

### `freee-api-skill`

- upstream: [freee/freee-mcp `skills/freee-api-skill`](https://github.com/freee/freee-mcp/tree/main/skills/freee-api-skill)
- release: [v0.30.2](https://github.com/freee/freee-mcp/releases/tag/v0.30.2)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from the official upstream GitHub repository
- pin: `v0.30.2`
- reason: official freee distribution provides the API reference skill; keep it external and do not vendor it into this repo
- update note: inspect changes with `gh skill preview freee/freee-mcp freee-api-skill` and keep the skill pin aligned with the intended `freee-mcp` release

#### Claude Code / Codex refresh

repo root で実行する。

```bash
gh skill install freee/freee-mcp freee-api-skill --pin v0.30.2 --agent claude-code --scope user --force
gh skill install freee/freee-mcp freee-api-skill --pin v0.30.2 --agent codex --scope user --force --dir "$HOME/.codex/skills"
```

### `vercel-cli`

- upstream: [vercel/vercel `skills/vercel-cli`](https://github.com/vercel/vercel/tree/main/skills/vercel-cli)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from the official upstream GitHub repository
- upstream tag: `@vercel/static-build@2.11.13`
- pin: `6331571e2fe14de31a01d00deead9e7a349e53a6` (the tag's commit; `gh skill --pin` cannot parse the tag's two `@` characters)
- reason: use the official CLI workflow and safety guidance without vendoring the large reference set into this repo
- update note: inspect changes with `gh skill preview vercel/vercel vercel-cli` before updating both agents to the same ref

#### Claude Code / Codex refresh

repo root で実行する。

```bash
gh skill install vercel/vercel vercel-cli --pin 6331571e2fe14de31a01d00deead9e7a349e53a6 --agent claude-code --scope user --force
gh skill install vercel/vercel vercel-cli --pin 6331571e2fe14de31a01d00deead9e7a349e53a6 --agent codex --scope user --force --dir "$HOME/.codex/skills"
```

### `yomiyasu`

- upstream: [nanaism/yomiyasu `skills/yomiyasu`](https://github.com/nanaism/yomiyasu/tree/main/skills/yomiyasu)
- status: installed globally for Claude Code and Codex
- install mode: direct `gh skill install` from upstream GitHub repository
- pin: `v2.1.1`
- reason: AI 生成の日本語を名前指定時だけ推敲する third-party skill で、repo へ vendor せず upstream release を使う
- update note: inspect changes with `gh skill preview nanaism/yomiyasu yomiyasu` and refresh both agents to the same release

#### Claude Code / Codex install

repo root で実行する。

```bash
gh skill install nanaism/yomiyasu yomiyasu --pin v2.1.1 --agent claude-code --scope user --force
gh skill install nanaism/yomiyasu yomiyasu --pin v2.1.1 --agent codex --scope user --force --dir "$HOME/.codex/skills"
```
