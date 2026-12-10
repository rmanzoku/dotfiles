---
title: "ADR 0088: Cloudflare 公式 plugin（cloudflare/skills）を Claude Code と Codex の両方に入れる"
status: accepted
date: 2026-12-10
worked_at: 2026-12-10 JST
agent_model: "Claude Opus 5.5 (claude-opus-5-5)"
---

# Context

Cloudflare Workers の project で、AI が手持ちの知識だけで依存の版と CLI を選んだ。その結果、wrangler 4.72.0（2026-03）など 9 か月前の版で設計が固まっていた。Cloudflare 公式の `cf` CLI が 2026-12-08 に 1.0.0 になっていたことにも気づいていなかった。

Cloudflare は公式の plugin [cloudflare/skills](https://github.com/cloudflare/skills) を公開している。この plugin には次の 2 つが入っている。

- skill: `cf-cli`、`wrangler`、`workers-best-practices` など。どれも、覚えている知識より先に最新の文書を調べるよう作られている。
- MCP server: Cloudflare の API と文書を読む `cloudflare` server。

利用者から、この plugin をマシン全体に入れて dotfiles で管理するよう指示があった。

# Decision

- Claude Code: ADR 0012 と同じ形をとる。`dot_claude/private_settings.json` の `extraKnownMarketplaces` に `cloudflare`（GitHub の `cloudflare/skills`）を、`enabledPlugins` に `cloudflare@cloudflare` を足す。
- Codex: `dot_codex/modify_private_config.toml.tmpl` の managed block に `[plugins."cloudflare@cloudflare"]` と `[marketplaces.cloudflare]`（git source）を足す。Codex 側の対応する設定項目があるので、両方にそろえる。
- plugin 同梱の skill は、`docs/skills-install-manifest.md` の parity 対象外とする（既存の規則のとおり）。`gh skill` で個別に入れることはしない。
- install cache（`~/.claude/plugins/`、`~/.codex/plugins/cache`）は、これまでどおり管理しない。

# Consequences

- 新しいマシンでは、settings を反映したあとに plugin の install が 1 回必要になる。
  - Claude Code: `claude plugin install cloudflare@cloudflare --scope user`
  - Codex: `codex plugin add cloudflare@cloudflare`
- MCP server の `cloudflare` は、使うときに Cloudflare account への OAuth を求める。認証情報は各 host の管理に任せ、dotfiles には入れない。
- plugin を外すときは、両方の設定から同じターンで消す。
