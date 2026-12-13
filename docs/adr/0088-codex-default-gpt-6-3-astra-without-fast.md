---
title: "ADR 0088: Codex の既定モデルを gpt-6.3-astra にし、Fast をやめる"
status: accepted
date: 2026-12-13
worked_at: 2026-12-13 JST
agent_model: "Claude Opus 5.5 (claude-opus-5-5)"
supersedes_in_part: "ADR 0086（Codex parent の既定モデルと service_tier）"
---

# Context

2026-12-13 の Codex model catalog（`~/.codex/models_cache.json`）に `gpt-6.3-astra` が加わった（既定の effort は `medium`）。利用者から次の指示があった。

- 「CodexのAstraが６.３になったのでデフォルトにしましょう。コーディングは変わらずSolのままで良いです。」
- 「Fastmodeも無効にしてください。」

ADR 0086 では、Codex parent の既定を `gpt-6.2-sol` / `medium` とし、`service_tier = "fast"` で Fast を既定にしていた。

# Decision

1. Codex parent の既定を `gpt-6.3-astra` にする。`model_reasoning_effort` は `medium` のまま変えない。
2. `service_tier` を managed 設定から外し、Fast を使わない。
3. コーディングの worker は Sol のままとし、既定には頼らず、作業 repo の resolver と runner の `--model` で指定する。
4. agent 定義（`dot_codex/agents/`）のモデルは、今回の指示の範囲外なので変えない。

# Consequences

- `--model` を渡さずに Codex を起動すると `gpt-6.3-astra` で動く。コーディングを Codex に任せる repo は、`--model` を明示しているかを確かめる。
- `modify_` script は managed key を上書きするだけで、managed から外したキーを target から消さない。今回は target の `service_tier` の行を手で消した。
- Fast を再び使うときは、費用の方針と合わせて ADR を更新する。
