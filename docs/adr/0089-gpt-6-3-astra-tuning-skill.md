---
title: "ADR 0089: GPT-6.3 Astra の prompt 整備を別 skill（gpt-6-3-astra-tuning）にする"
status: accepted
date: 2026-12-13
worked_at: 2026-12-13 JST
agent_model: "Claude Opus 5.5 (claude-opus-5-5)"
---

# Context

OpenAI が `gpt-6.3-astra` を公開した（ChatGPT の release notes では 2026-12-11）。利用者から、公式ドキュメント（latest-model guide、発表記事、ChatGPT のモデル選択と release notes、Codex の `openai-docs` skill）をもとに Astra 向けのチューニング skill を作るよう指示があった。

6.3 の公式 prompting guidance は、6.2 と次の点で観点が異なる。

- 移行の最初に、書式・コーディング style・frontend design の広い指示を削って比べる。
- 判断の独立性、部分的な障害での残りの完了、依頼と異なる結果への差し替え前の確認、進捗の報告、他者向けの文章を扱う。
- 発表記事と system card は、警告を越えて続ける、依頼の外の操作をする傾向を報告している。
- Codex の 6.3 用組み込み指示は、完遂、許可を求める場面、利用者・policy・技術的依存に由来しない規則を作らないことを、すでに強く指示している。
- Pro mode と Ultrafast が非対応になり、persistent reasoning、audio、video が加わった。

6.3 の variant は公式資料上 Astra だけで、コーディングの worker には `gpt-6.2-sol` を使い続ける（ADR 0088）。

# Decision

1. `gpt-6.3-astra` 向けの整備は新しい skill `gpt-6-3-astra-tuning` に置き、`gpt-6-2-tuning` には混ぜない。6.2 の「最後まで進めさせる」補正と、6.3 の「組み込み指示と重ねない・境界を書く」補正が同じ観点で逆向きに並ぶのを避けるため（ADR 0087 と同じ理由）。
2. `gpt-6-2-tuning` は `gpt-6.2-sol` と `gpt-6.2-astra` の担当として残し、description と本文に 6.3 Astra は新しい skill を使うと書く。`gpt-6-tuning` にも同じ案内を足す。
3. 6.3 の公式資料が触れていない 6.2 の補正（instructions の置き場所、prefix、完了前の確認パス）は、新しい skill の「持ち越しで確かめること」に置き、断定しない。
4. `codex-runner` の `gpt-6` prompt profile は 6.3 Astra にもそのまま当たるので、runner は変えず、SKILL.md のモデル名の列挙だけを更新する。

# Consequences

- 3 つの tuning skill を Claude Code と Codex に配備し、`docs/skills-install-manifest.md` に追記する。
- API の effort の既定値、Codex で persistent mode を有効にする方法、6.2 の補正が 6.3 でも要るかは未確認で、skill の未確認事項に残した。
- `gpt-6.2-astra` を使わなくなっても、`gpt-6.2-sol` を worker に使う間は `gpt-6-2-tuning` を残す。
