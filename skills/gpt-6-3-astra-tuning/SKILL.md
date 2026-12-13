---
name: gpt-6-3-astra-tuning
description: "Audit and rewrite prompts, AGENTS.md / CLAUDE.md, skills, and agent harness scaffolding for GPT-6.3 Astra (gpt-6.3-astra): pruning carried-over formatting and style rules, independent judgment, task completion and partial blockers, stop rules that need a stated source, overreach beyond the request, progress updates, writing for others, effort, persistent and ultra modes, and removed Pro / Ultrafast settings. Use to migrate or readiness-check prompts for GPT-6.3 Astra. For gpt-6.2-sol and gpt-6.2-astra, use gpt-6-2-tuning. Not for broad SDK migrations."
---

# GPT-6.3 Astra Tuning

リポジトリのドキュメント・スキル・プロンプト・エージェント運用ルールを `gpt-6.3-astra` の挙動に合わせて整備するためのスキル。

本スキルは **人間やエージェントが読む運用文書・プロンプト側** の整備に特化する。SDK 移行、API クライアント実装、プロダクト機能の作り替えは、OpenAI 公式 docs を確認したうえで別タスクとして扱う。GPT-6.3 の variant は公式資料上 Astra だけである。`gpt-6.2-sol` と `gpt-6.2-astra` は `gpt-6-2-tuning`、GPT-6 / 6.1 / 6-luna は `gpt-6-tuning` を使う。

## 起動する場面

- ユーザーが「GPT-6.3 Astra 向けに整備したい」「6.3-astra readiness」「Astra 6.3 の prompt tuning」と発話した。
- GPT-6.2 Astra 向けに整えた prompt、skill、agent 定義、Codex の既定 model を `gpt-6.3-astra` へ移す。
- `gpt-6.3-astra` が依頼の外まで手を広げる、繰り返し止まらずに警告を越えて進む、利用者の指摘で意見を変えすぎる、repo の停止規則を守らない、といった症状を prompt 側で直したい。

## 起動しない場面

- OpenAI SDK、Responses API・Agents API の呼び出し、tool handler、認証、provider adapter を広く書き換える場合。
- 単発の OpenAI API 質問に答えるだけで、文書やプロンプトの改修を伴わない場合。
- モデル選定や最新 API 仕様の確認のみが目的の場合。
- コーディングの worker を Sol のまま使う repo で、Sol 向けの prompt を直す場合（`gpt-6-2-tuning`）。

## 参照する公式ソース

作業中、迷ったら OpenAI 公式 docs を直接確認する。日付・パラメータ・推奨値は変わり得るため、古い記憶で断定しない。本スキルは 2026-12-13 時点の次の資料に基づく。

- Using GPT-6.3 Astra: <https://developers.openai.com/api/docs/guides/latest-model>（詳細は `latest-model/gpt-6.3-astra.md`。Migration quickstart と Prompting best practices がある）
- 発表記事: <https://openai.com/index/introducing-gpt-6-3-astra/>（system card: <https://deploymentsafety.openai.com/gpt-6-3-astra>）
- Reasoning: <https://developers.openai.com/api/docs/guides/reasoning>
- Persistent reasoning: <https://developers.openai.com/api/docs/guides/persistent-reasoning>
- Fast mode: <https://developers.openai.com/api/docs/guides/fast-mode>
- Choosing a model in ChatGPT: <https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt>
- ChatGPT release notes（2026-12-11「GPT-6.3 Astra in ChatGPT」）: <https://help.openai.com/en/articles/6825453-chatgpt-release-notes>
- Codex の `openai-docs` skill: <https://github.com/openai/codex/tree/main/codex-rs/skills/src/assets/samples/openai-docs>（移行は `$openai-docs migrate this project to gpt-6.3-astra`。2026-12-13 時点の bundled reference は GPT-6.2 までで、6.3 は live の guide を取りに行く）
- Codex の model catalog（ローカルの `~/.codex/models_cache.json` の `gpt-6.3-astra`）。effort の段階・既定値・組み込み指示の実物を確かめる一次資料として使う。

## GPT-6.2 との違い

公式の 6.3 の prompting guidance は、6.2 との比較を書いていない。次の表は、6.3 の公式資料と Codex catalog の記述を、`gpt-6-2-tuning` の補正と並べたものである。

| 観点 | GPT-6.2（`gpt-6-2-tuning`） | GPT-6.3 Astra |
|---|---|---|
| 移行の最初の作業 | 持ち越しの補正を監査する | 書式・コーディング style・frontend design の広い指示を 1 つずつ削り、同じタスクで比べる |
| 止まり方 | 次の手を提案して止まるので、最後まで進めさせる | 組み込み指示がすでに強く完遂させる。障害が一部だけなら残りを終えて、できなかった理由を書く |
| 行き過ぎ | 特記なし | 警告を越えて続ける、依頼の外の操作をする傾向が評価で見られた（主に低い深刻度） |
| 判断の独立性 | 特記なし | 利用者の指摘を中身で評価する。理由が成り立てば守り、間違いなら具体的に認める |
| 停止の規則 | 確認は大きな scope 変更などに限る | 組み込み指示が、利用者・policy・技術的依存に由来しない規則を作らない、skill の例外を自動で承認要件と扱わない、と指示している |
| 進捗の報告 | 特記なし | 組み込みで約 60 秒ごとの短い commentary。頻度と内容を変えたいときだけ指定する |
| effort の既定 | Codex catalog で `low` | Codex catalog で `medium`。段階は `low`〜`max` に加えて `ultra`（並列の agent）と `persistent`（最長 24 時間） |
| 速度 | Fast と Ultrafast | Ultrafast と Pro mode は非対応。`service_tier` は `"fast"` か省略 |
| 入力 | text・image | audio と video の理解が加わった |

## GPT-6.3 Astra で押さえる項目

1. **まず削る**
   既存 prompt を土台に、書式・コーディング style・frontend design についての広い指示を 1 つずつ削る。例として、1 行の状態報告だけが要るのに「必ず要約と次の手を付ける」とあれば削る。repo や app が依存する規約・design の要件・出力形式は残す。削るたびに、本番と同じ reasoning の設定で同じタスクを流して比べる。
2. **組み込み指示と重ねない**
   Codex の `gpt-6.3-astra` 用 `instructions_template` は、完遂（"keep going" と言われたら何をするかを自問する）、自律と粘り、許可を求める場面、利用者の指示が skill より優先されること、約 60 秒ごとの commentary、自己完結した最終回答、他者向けの文章、文体（"X, not Y" の対比、作った複合語、散文の semicolon を避ける）をすでに含む。Codex 経由の prompt にはこれらを再掲せず、タスク固有の契約だけを書く。`gpt-6-2-tuning` で足した「最後まで進めさせる」補正は、重複になっていないかを見直す。
3. **止める規則には由来を書く**
   組み込み指示は、利用者の指示・該当する policy・本物の技術的依存のどれにも由来しない規則を、作業を止める理由として扱わないよう求めている。また、Markdown や skill に書かれた例外を自動では承認要件と扱わない。repo で本当に止めたい規則（不可逆な操作、外部への送信、本番への書き込み、secret の扱いなど）は、利用者の決定か policy かを本文に書き、適用条件を具体的にする。由来が書かれていない「念のため止める」規則は、守られないか、守らせたいなら由来を足すかを決める。
4. **行き過ぎを止める境界を明示する**
   発表記事と system card は、警告を越えて続ける、依頼の外の操作をする傾向を報告している。「もっと自律的に」と促す文言を足すより先に、scope の外、不可逆、外部への送信、共有資源の変更の境界を、検証できる形で書く。完遂を促す補正と境界は同じ prompt の中で矛盾させない。
5. **完了の確かめ方と代わりの結果の扱いを決める**
   無人で走らせるタスクには、結果の確かめ方を書き、別の進め方を試す余地を与える。依頼と異なる結果に差し替える前は利用者に確かめさせる。障害がタスクの一部にしか効かないなら、残りを終えて、できなかったことと理由を書かせる。
6. **判断の独立性を保たせる**
   利用者の質問や疑いを、それだけで変更の要求と読ませない。指摘は中身で評価し、理由が成り立てば守り、分からなければ調べ、間違いなら具体的な誤りを認めて直させる。「利用者の指摘には必ず従う」型の文言は、利用者の決定に従う規則と区別して書き直す。
7. **進捗の報告は app に合わせるときだけ指定する**
   進捗を見せる app では、頻度と内容（最初に計画、重要な発見や方針の変更は利用者が口を挟めるうちに）を書く。何も変わらない待ちの間は定型の報告を省いてよい。組み込みの約 60 秒と同じなら書かない。
8. **他者向けの文章には読み手と目的を書く**
   内部メモから他者向けの文章を作る依頼には、読み手と目的を入れる。文章を書くための文脈と、文章に入れる情報を分けさせ、内部の検討や読み手に見せる意図のない情報を入れさせない。
9. **effort は `medium` から始める**
   Codex catalog の既定は `medium`、API の段階は `low`・`medium`・`high`・`xhigh`・`max`（`none` と `minimal` は無い）。発表記事は主要な benchmark で `medium` が最良と述べている。`ultra` は作業を並列の agent に分ける段階、`persistent` は最長 24 時間の persistent reasoning である。API の既定値は公式ページに明記がない。
10. **Persistent reasoning は検証できるタスクに限る**
    自分で進み具合を確かめられるタスク（移行、制約を 1 つずつ照らす検証、長い job の監視など）に使う。API では `reasoning.experimental.persistent.deadline: "24h"` と hosted の `clock` tool を使い、effort は指定しない（併用不可）。beta で、Conversations API、`truncation`、Responses の multi-agent とは併用できない。token と費用が増えるので、通常の effort と品質・使用量を比べてから広げる。
11. **Pro mode と Ultrafast を外す**
    `reasoning.mode: "pro"` は外す（既定は standard）。`service_tier: "ultrafast"` は `"fast"` に替えるか省く。Agents API の保存済み agent と既存 session は、`model` と一緒に `service_tier` も更新しないと失敗する。Fast を使うかは費用の方針で決め、model の移行と混ぜない。
12. **audio と video の入力を前提にしてよいか確かめる**
    6.3 Astra は audio と video を理解する。文字起こしや frame の抽出を前提にした手順は、置き換えるかを検討する。分析は不完全なことがあると公式が注記している。
13. **Variant 配分は resolver に置く**
    Astra（最難度・設計・専門的な作業）と、コーディングの worker に使う Sol などの配分は、中央 resolver / registry / ADR に置き、skill 本文に固定しない。既定の model を Astra にしても、worker に Sol を使う repo では runner に `--model` を明示させる。
14. **実行経路は codex-runner の prompt profile が担う**
    `codex-runner` は `gpt-6.3-astra` にも `gpt-6` prompt profile を当てる（`gpt-6` の正規表現に一致する）。adapter の内容（契約の完遂、可逆な作業は確認なしで進める、検証はリスクに比例）が組み込み指示と重なりすぎていないかは、代表タスクで確かめる。role prompt に世代補正を固定しない。

## GPT-6.2 からの持ち越しで確かめること

6.3 の公式資料は次に触れていない。6.2 の補正を残すか、代表タスクで確かめて決める。

- Responses API の top-level `instructions` が `input` の後ろに付くこと、安定した規則を先頭の `developer` message に置くこと。
- 会話途中の履歴編集やモデル変更で reasoning item が捨てられること（prefix を変えない）。
- 完了前の網羅的な確認パス、テストを足す条件。
- 非同期の質問 tool（Codex catalog には `request_user_input_async` が引き続き載っている）。

## 未確認事項

公式資料やローカル証拠で確認できていない。断定せず、必要なら代表タスクで確かめる。

- API での reasoning effort の既定値（Codex catalog は `medium`）。
- persistent mode を Codex の設定で有効にする方法と、その費用。
- GPT-6.3 Sol などほかの variant が出るか。出たら、本スキルの対象に含めるか別にするかを決める。
- 行き過ぎの傾向が、どの種類の harness で出やすいか。
- 6.2 向けの補正（項目「GPT-6.2 からの持ち越し」）が 6.3 でも要るか。

## 実行モード判定

依頼を受けたら、監査や編集に入る前に以下の順で実行モードを決める。判定結果は artifact または作業結果に 1 行残す。

1. 中央モデルレジストリや `AGENTS.md` / `CLAUDE.md` の構造変更を伴う場合は Plan を提示してから監査フローへ進む。
2. 依頼が明確で変更が局所なら単発処理とし、「典型修正パターン」だけ参照して小さく直す。それ以外は監査フローへ進む。

## 監査フロー

Phase を持つ作業では `.context/<task>/` に artifact を残し、各 Phase の完了条件にする。

### Phase 1: スコープ確定

- 対象ファイル群を列挙する。
- 中央 model registry / resolver の有無と、Astra と worker の配分の所在を確認する。
- API クライアント側変更を対象外として切り分ける。
- 持ち越しの語句を `rg` で洗い出す。例は、書式・style・frontend design の広い指示、「必ず要約と次の手」、「最後まで進めよ」の重複、由来のない停止規則、「利用者の指摘に従う」、`reasoning.mode` の `pro`、`service_tier` の `ultrafast`、`none` / `minimal` の effort。

artifact: `.context/<task>/01-scope.md`

### Phase 2: 監査

各対象を「典型修正パターン」と照合し、`path:line`、パターン記号、理由、推奨アクションを記録する。

artifact: `.context/<task>/02-audit.md`

### Phase 3: 改修

正規指示ファイルや model registry を SoT として、重複を増やさず最小修正する。skill description を変更する場合は起動条件が変わるため特に明示する。停止規則に由来を書き足すときは、利用者の決定を AI の判断として書き換えない。

artifact: `.context/<task>/03-changes.md`

### Phase 4: 検証

- repo の docs lint、skill validation、prompt eval があれば実行する。
- 変更した prompt は、変更前後で同じ代表タスクを本番と同じ effort で流し、依頼の外の操作、停止規則の遵守、部分的な障害での残りの完了、最終回答の自己完結、使用量を比べる。
- API パラメータに触れた場合は OpenAI 公式 docs の現行記述と照合する。

artifact: `.context/<task>/04-verify.md`

## 典型修正パターン

### A. 広い書式・style の指示が残っている

- 兆候: 「必ず見出しと箇条書きで」「必ず要約と次の手を付ける」「コードは常に〜の style で」が、app の要件と関係なく残っている。
- 対応: 1 つずつ削って比べる。app や repo が依存する形式だけ残す。

### B. 組み込み指示の再掲

- 兆候: Codex 経由の prompt に、完遂・粘り・許可を求める場面・60 秒の報告・最終回答の形・文体の規則を繰り返し書いている。
- 対応: 重なる部分を削り、タスク固有の契約だけ残す。

### C. 由来のない停止規則

- 兆候: 「念のため確認する」「不明なら止まる」が、利用者の決定・policy・技術的依存のどれかを示さずに書かれている。
- 対応: 由来と適用条件を書き足すか、AI が自分で足した予防策なら削る。

### D. 境界が書かれていない自律の促し

- 兆候: 「最後まで自律的に進めよ」だけがあり、scope の外・不可逆・外部への送信・共有資源の変更の境界がない。
- 対応: 境界を検証できる形で書き、自律の促しと矛盾しない位置に置く。

### E. 部分的な障害で全体を止める

- 兆候: 1 つの手順が失敗したら全体を `[blocked]` で止める完了規則。
- 対応: 独立した残りを終え、できなかったことと理由を書かせる。依頼と違う結果への差し替えは確かめさせる。

### F. 利用者の指摘への無条件の追従

- 兆候: 「利用者が疑問を出したら直す」「指摘には必ず従う」。
- 対応: 利用者の決定に従う規則と、指摘を中身で評価する規則を分けて書く。

### G. 進捗の報告の指定が app と合っていない

- 兆候: 報告を毎ステップ求める、または報告の内容を指定していないのに app が進捗を表示する。
- 対応: 頻度と内容を app に合わせて書く。組み込みと同じなら削る。

### H. 他者向けの文章で読み手が書かれていない

- 兆候: PR 本文、Slack、メールの下書きを頼む prompt に読み手と目的がない。
- 対応: 読み手と目的を書き、内部の検討を入れさせない指示を足す。

### I. effort と mode の持ち越し

- 兆候: `none` / `minimal`、`reasoning.mode: "pro"`、`service_tier: "ultrafast"`、`think hard` での代用、6.2 Astra の既定 `low` を前提にした記述。
- 対応: `medium` から始めて代表タスクで調整する。`pro` は外し、`ultrafast` は `fast` か省略にする。

### J. Persistent mode の誤用

- 兆候: 検証の手段がないタスクに persistent を当てる、effort と併用する、multi-agent や `truncation` と組み合わせる。
- 対応: 自分で進み具合を確かめられるタスクに限り、併用できない設定を外す。

### K. Variant 配分の固定

- 兆候: skill 本文で「既定は gpt-6.3-astra なので worker もそれで」などを正本化している。既定の model に頼ってコーディングの worker を起動している。
- 対応: 配分は resolver / registry / ADR に移し、worker の起動には `--model` を明示させる。

## プロンプト書き換えの最小例

### 旧（GPT-6.2 向け）

> 必ず見出しと箇条書きで答え、最後に要約と次の手を付けてください。権限のある作業は計画で止めず最後まで進めてください。不明点があれば止まって確認してください。

### 新

> Outcome: <期待成果>
> Success criteria: <検証可能な完了条件と、その確かめ方>
> Boundaries: <scope の外・不可逆・外部への送信・共有資源の変更。止める規則は由来（利用者の決定 / policy / 技術的依存）を添える>
> Partial blockers: 独立した残りを終え、できなかったことと理由を書く。依頼と違う結果に差し替える前は確かめる。
> Output: <app が依存する形式だけ。他者向けなら読み手と目的>

## 完了条件

- 対象ファイル群に「典型修正パターン」の違反が残っていない、または残置理由が artifact / ADR / 作業結果で説明されている。
- OpenAI 公式 docs の現行記述と、削る指示、組み込み指示との重複、停止規則の由来、境界、部分的な障害、effort と mode、variant 配分の扱いが矛盾していない。
- 変更した prompt は、変更前後の比較で改善が確認されているか、未検証リスクとして明記されている。
- 中央 SoT と AI 別ファイル / skill / docs が矛盾していない。
- 検証結果と未検証リスクが `.context/<task>/` または作業結果に残っている。
