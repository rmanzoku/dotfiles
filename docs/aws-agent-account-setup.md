---
title: "AWS に AI Agent 用アカウントを導入する手順書"
date: 2026-12-28
agent_model: "Claude Code / claude-opus-5-6"
---

# AWS に AI Agent 用アカウントを導入する手順書

AI Agent が AWS を操作するための IAM ユーザー `Agent` を、新しい AWS アカウントに用意する手順です。会社やプロジェクトを問わず使えるように、固有の値は `<...>` で示しています。実際の値は、このリポジトリではなく各プロジェクトの private な台帳に記録します。

`credential_process` の仕様、承認が切れる条件、EC2 への接続は [aws-agent-access.md](aws-agent-access.md) にあります。

## 1. できあがる構成

- AWS アカウントごとに、AI 専用の IAM ユーザー `Agent` を1つ置く。コンソールログインはなく、アクセスキーだけを持つ。
- 権限は、AWS 管理ポリシー `PowerUserAccess` と、自作のポリシー `AgentGuardrails` の2つ。`AgentGuardrails` は、IAM ユーザーやキーの変更、予約購入、監査ログの停止、決めた IP 以外からの操作を禁止する。
- アクセスキーは 1Password だけに置く。AWS CLI・SDK・Terraform は、`credential_process` を通じて実行時に受け取る。
- 誰が `Agent` を使えるかは、1Password の vault の共有メンバーで決まる。
- 状態を変える操作は、AI が対象・差分・影響・戻し方を示し、人が承認してから行う。IAM では承認を強制できないので、運用で守る。

**防げないこと**：`Agent` はロールを作れるため、管理者権限のロールを作って引き受ければ、この制限の外に出られます。`AgentGuardrails` は事故を防ぐもので、意図的な回避は止められません。CDK も専用のロールを引き受けて deploy するので、`Agent` に付けた禁止は効きません。CDK を使うなら、そのロールにも同じ禁止を付けます。

## 2. 始める前に決めること

| 決めること | 選び方 |
|---|---|
| この方式を使ってよいか | 顧客のアカウントなら、長期アクセスキーの発行と AI の利用が許されるかを先に確認する。SSO が必須なら、この手順は使わない |
| 権限の型 | 下の表から選ぶ |
| 別名 `<alias>` | プロジェクトと環境がわかる短い名前（例: `foo-prod`） |
| profile 名 `<profile>` | `<組織>-<alias>`。Terraform も同じ名前を参照するので、後から変えない |
| 1Password の vault | 会社や顧客ごとに分ける。別の会社の vault に混ぜない |
| 固定の送信元 IP `<EGRESS_IP>` | VPN や Tailscale exit node の IPv4 アドレス |
| 締め出されたときの入口 | `Agent` とは別の管理者。コンソール専用、MFA あり、アクセスキーなし。root でもよい |

| 型 | 使う場面 | `Agent` に付けるもの |
|---|---|---|
| A. 標準 | 通常のアカウント | `PowerUserAccess` ＋ `AgentGuardrails` |
| B. 固定 IP なし | 固定の送信元 IP を用意できない | A から `DenyUnlessFromExitNode` を除く。キーが漏れるとどこからでも使われるので、できるだけ A にする |
| C. 読み取り専用 | 暗号資産の署名鍵など、使われると取り返しがつかない KMS キーがある | `ReadOnlyAccess` のみ |

## 3. 作業端末の準備（端末ごとに1回）

必要なもの：

- AWS CLI v2、`jq`、1Password アプリと `op`（アプリの「CLI と連携」を有効にする）
- `op-aws-credential-process`：1Password からキーを取り出して AWS に渡す
- `with-exit-node`：exit node を有効にしてコマンドを実行し、終わったら元の状態に戻す（型 A で Tailscale を使う場合）
- `session-manager-plugin`：EC2 に入る場合だけ

`op-aws-credential-process` と `with-exit-node` は `~/.local/bin/` に置きます。どちらもこのリポジトリの chezmoi で配置されます。

`with-exit-node` の接続先は、既定ではこのリポジトリの所有者の exit node です。別の exit node を使うときは、環境変数 `EXIT_NODE` に名前を指定します。`EXPECTED_IP` に `<EGRESS_IP>` を指定すると、IP が違うときに実行を止めます。

## 4. 導入手順

**［人］** は管理者が、**［AI］** は AI が行う作業です。
型 B・C では、コマンドの先頭の `with-exit-node` を省きます。

### 手順1［人］締め出されたときの入口を確かめる

`Agent` 以外の管理者でコンソールに入れることと、MFA が有効なことを確認します。IP 制限を付けた後に送信元 IP が変わると、`Agent` では入れなくなるためです。

### 手順2［人］`Agent` を作り、キーを 1Password に保存する

1. IAM コンソールで、ユーザー `Agent` を作る。コンソールアクセスは付けない。
2. `AdministratorAccess` を一時的に付ける（手順6で外す）。型 C の場合は `ReadOnlyAccess` だけを付ける。
3. アクセスキーを1つ発行する。
4. 1Password に「API Credential」の item を作り、アクセスキー ID を `username`、シークレットを `credential` に保存する。item 名は `<プロジェクト名> - AWS IAM (Agent)` とする。

キーをチャットやファイルに貼らないでください。item は複製して使い回さず、毎回新しく作ります。複製して改名すると、別のアカウントのキーを参照する事故が起きます。

> 請求代行会社のポータルからは `Agent` を作らないでください。MFA 必須のポリシーが自動で付くことがあり、その場合、アクセスキーだけの `Agent` は全操作を拒否されます。

> AI に一時的な管理者権限を渡したくない場合は、手順4のポリシー作成と付与も人がコンソールで行います。その場合は `AdministratorAccess` を付けず、手順6は省きます。

### 手順3［AI］profile を設定して、つながることを確かめる

1Password の ID を調べます。`op://` の参照に括弧入りの名前は使えないので、名前ではなく ID を使います。`jq` で ID とラベルだけを取り出し、値は表示しません。

```bash
op vault get "<vault 名>" --account <1Password のサインインアドレス> --format json | jq -r .id
```

```bash
op item get "<item 名>" --vault "<vault 名>" --account <1Password のサインインアドレス> --format json | jq -r '.id, (.fields[] | [.id, .label] | @tsv)'
```

`~/.config/op/aws/<profile>.env` を作ります。中身は次の2行だけで、行末コメントは書けません。

```ini
AWS_ACCESS_KEY_ID=op://<vault ID>/<item ID>/username
AWS_SECRET_ACCESS_KEY=op://<vault ID>/<item ID>/credential
```

```bash
chmod 600 ~/.config/op/aws/<profile>.env
```

`~/.aws/config` に profile を足します。

```ini
[profile <profile>]
region = ap-northeast-1
credential_process = "/Users/<user>/.local/bin/op-aws-credential-process" --env-file "/Users/<user>/.config/op/aws/<profile>.env" --account <1Password のサインインアドレス>
```

- パスは絶対パスで書く。`~` や `$HOME` は使えない。
- `--account` は最後に置き、引用符で囲まない。値の先頭と末尾が両方とも引用符だと、Terraform で起動に失敗する。

つながったアカウントを確認します。アカウント ID が目的のもので、ARN の末尾が `user/Agent` なら成功です。

```bash
aws --profile <profile> sts get-caller-identity
```

型 C はここで手順5に進みます。

### 手順4［AI］ガードレールを作って付ける

作るポリシーと対象のアカウントを人に示し、承認を得てから実行します。

1. 付録 A の JSON を `agent-guardrails.json` として保存し、`<EGRESS_IP>` を置き換える。型 B では `DenyUnlessFromExitNode` のブロックを消す。
2. 次の3つを**この順番で**実行する。型 A では必ず固定 IP を経由する。経由せずに付けると、その場で締め出される。

```bash
with-exit-node aws --profile <profile> iam create-policy --policy-name AgentGuardrails --policy-document file://agent-guardrails.json
```

```bash
with-exit-node aws --profile <profile> iam attach-user-policy --user-name Agent --policy-arn arn:aws:iam::aws:policy/PowerUserAccess
```

```bash
with-exit-node aws --profile <profile> iam attach-user-policy --user-name Agent --policy-arn arn:aws:iam::<アカウント ID>:policy/AgentGuardrails
```

`with-exit-node` が表示する `egress IP` が `<EGRESS_IP>` と同じことを、毎回確かめます。

### 手順5［AI］効いていることを確かめる

型 A・B は、付録 B のスクリプトを実行します。購入や監査ログの停止を実際に試さずに、許可と拒否を判定できます。型 B では、最後の「固定 IP 以外から」の行が `allowed` になります。

```bash
with-exit-node bash verify-agent.sh <profile> <EGRESS_IP>
```

型 A では、固定 IP を経由しない実際の呼び出しが拒否されることも確かめます。exit node を無効にしても約1分は古い経路が残るので、先に IP が変わったことを確認します。

```bash
/usr/bin/curl -4 -s https://checkip.amazonaws.com
```

```bash
aws --profile <profile> ec2 describe-regions --query 'length(Regions)'
```

`explicit deny in an identity-based policy` と出れば成功です。`sts get-caller-identity` は IP 制限があっても必ず成功するので、この確認には使えません。

型 C は、付録 B のスクリプトではなく次のコマンドを使います。`DescribeKey` だけが `allowed` なら成功です。

```bash
aws --profile <profile> iam simulate-principal-policy --policy-source-arn arn:aws:iam::<アカウント ID>:user/Agent --action-names kms:Sign kms:ScheduleKeyDeletion kms:PutKeyPolicy kms:CreateGrant iam:CreateRole iam:CreateAccessKey kms:DescribeKey --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output text
```

KMS のキーポリシーが `Agent` に直接許可を与えていると、この結果だけでは判断できません。キーポリシーも確認します。

### 手順6［人］一時的な管理者権限を外す

コンソールで `Agent` から `AdministratorAccess` を外します。ガードレールを付けた後は、`Agent` が自分で外すことはできません。

外した後、AI が確認します。`PowerUserAccess` と `AgentGuardrails` の2つだけなら完了です。

```bash
with-exit-node aws --profile <profile> iam list-attached-user-policies --user-name Agent --query 'AttachedPolicies[].PolicyName' --output text
```

### 手順7［AI］プロジェクトに記録する

- アカウント台帳に、アカウント ID、別名、vault、profile 名、選んだ型、締め出されたときの入口、確認日を書く。キーや `op://` の参照は書かない。
- プロジェクトの `AGENTS.md` に、付録 C の文を足す。

EC2 があるアカウントでは、続けて次も行います。どれも変更なので、承認を得てから実行します。

1. インスタンスのロールに `AmazonSSMManagedInstanceCore` を付け、`aws ssm start-session` で入れることを確かめる。
2. 確認できたら、セキュリティグループの 22 番ポートを `<EGRESS_IP>/32` だけに絞る。

## 5. 日常の使い方

- **AWS を触るとき**：`with-exit-node aws --profile <profile> ...` の形で実行する。
- **コマンドが多いとき**：1本のスクリプトにまとめて1回で実行する。1Password の承認が1回で済みやすい。
- **長い処理**：Mac の画面をロックすると 1Password の承認が切れる。`op-cli-runner` skill にある `with_aws_session.sh` を使うと、最初の承認だけで既定4時間動く。この方法では IAM の操作はできない。
- **定期実行**：人が承認できない時間に動く処理には、`Agent` を使わない。専用のロールを別に用意する。
- **ガードレールの変更**：`Agent` にはできない。管理者がコンソールで行う。

## 6. キーの交換と、使い終わったとき

- **定期交換**は180日ごと。vault のメンバーを外したときは、すぐに交換する。
- **交換の手順**：管理者が2本目のキーを発行し、1Password の**同じ item** を更新する。手順3の確認が通ったら、古いキーを無効にしてから削除する。
- **使い終わったとき**：管理者がキーを無効にし、問題がなければ `Agent` を削除する。端末の profile と env ファイル、1Password の item も片付ける。

## 7. うまくいかないとき

| 症状 | 原因と対処 |
|---|---|
| `explicit deny ... AgentGuardrails` が読み取りでも出る | 固定 IP を経由していない。`with-exit-node` を付ける |
| 別のアカウント ID が返る | env ファイルが別の item を指している。参照を直し、ほかの profile も全部確かめる |
| `authorization timeout`、`promptError` | 1Password の承認が間に合わなかったか、画面ロックで切れた。承認できる状態で実行し直す |
| IAM の操作だけ `InvalidClientTokenId` | `with_aws_session.sh` の一時認証情報を使っている。`--profile` で直接実行する |
| すべての操作が拒否される | MFA 必須のポリシーが `Agent` に付いていないか、固定 IP が変わっていないかを確認する。直すのは手順1の管理者 |

失敗したときに、別のアカウントや別のキーに切り替えて回避しないでください。

## 付録 A. `AgentGuardrails` の JSON

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "IAMReadOnly",
      "Effect": "Allow",
      "Action": [
        "iam:Get*",
        "iam:List*",
        "iam:GenerateCredentialReport",
        "iam:GenerateServiceLastAccessedDetails",
        "iam:SimulatePrincipalPolicy",
        "iam:SimulateCustomPolicy"
      ],
      "Resource": "*"
    },
    {
      "Sid": "TerraformManagedRolesAndPolicies",
      "Effect": "Allow",
      "Action": [
        "iam:CreateRole",
        "iam:DeleteRole",
        "iam:UpdateRole",
        "iam:UpdateAssumeRolePolicy",
        "iam:TagRole",
        "iam:UntagRole",
        "iam:PassRole",
        "iam:AttachRolePolicy",
        "iam:DetachRolePolicy",
        "iam:PutRolePolicy",
        "iam:DeleteRolePolicy",
        "iam:CreateInstanceProfile",
        "iam:DeleteInstanceProfile",
        "iam:AddRoleToInstanceProfile",
        "iam:RemoveRoleFromInstanceProfile",
        "iam:TagInstanceProfile",
        "iam:UntagInstanceProfile",
        "iam:CreatePolicy",
        "iam:DeletePolicy",
        "iam:CreatePolicyVersion",
        "iam:DeletePolicyVersion",
        "iam:TagPolicy",
        "iam:UntagPolicy"
      ],
      "Resource": [
        "arn:aws:iam::*:role/*",
        "arn:aws:iam::*:instance-profile/*",
        "arn:aws:iam::*:policy/*"
      ]
    },
    {
      "Sid": "DenyUserAndKeyWrites",
      "Effect": "Deny",
      "NotAction": [
        "iam:Get*",
        "iam:List*",
        "iam:GenerateServiceLastAccessedDetails",
        "iam:SimulatePrincipalPolicy"
      ],
      "Resource": [
        "arn:aws:iam::*:user/*",
        "arn:aws:iam::*:group/*",
        "arn:aws:iam::*:mfa/*",
        "arn:aws:iam::*:sms-mfa/*"
      ]
    },
    {
      "Sid": "ProtectAgentGuardrails",
      "Effect": "Deny",
      "Action": [
        "iam:CreatePolicyVersion",
        "iam:DeletePolicy",
        "iam:DeletePolicyVersion",
        "iam:SetDefaultPolicyVersion",
        "iam:TagPolicy",
        "iam:UntagPolicy"
      ],
      "Resource": "arn:aws:iam::*:policy/AgentGuardrails"
    },
    {
      "Sid": "DenyFinancialCommitments",
      "Effect": "Deny",
      "Action": [
        "ec2:PurchaseReservedInstancesOffering",
        "ec2:CreateReservedInstancesListing",
        "ec2:PurchaseHostReservation",
        "ec2:PurchaseCapacityBlockExtension",
        "rds:PurchaseReservedDBInstancesOffering",
        "elasticache:PurchaseReservedCacheNodesOffering",
        "redshift:PurchaseReservedNodeOffering",
        "es:PurchaseReservedInstanceOffering",
        "dynamodb:PurchaseReservedCapacityOfferings",
        "savingsplans:CreateSavingsPlan",
        "aws-marketplace:Subscribe",
        "shield:CreateSubscription"
      ],
      "Resource": "*"
    },
    {
      "Sid": "ProtectAuditTrail",
      "Effect": "Deny",
      "Action": [
        "cloudtrail:StopLogging",
        "cloudtrail:DeleteTrail",
        "cloudtrail:UpdateTrail",
        "cloudtrail:PutEventSelectors"
      ],
      "Resource": "*"
    },
    {
      "Sid": "DenyUnlessFromExitNode",
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": {
        "NotIpAddress": {
          "aws:SourceIp": [
            "<EGRESS_IP>/32"
          ]
        },
        "Bool": {
          "aws:ViaAWSService": "false"
        }
      }
    }
  ]
}
```

| Sid | 役割 |
|---|---|
| `IAMReadOnly` | IAM の読み取りを許可する |
| `TerraformManagedRolesAndPolicies` | Terraform で使うロールとポリシーの操作を許可する |
| `DenyUserAndKeyWrites` | ユーザー・グループ・キー・MFA の変更を禁止する |
| `ProtectAgentGuardrails` | このポリシー自身の変更を禁止する |
| `DenyFinancialCommitments` | 予約購入、Savings Plans、Marketplace の契約を禁止する |
| `ProtectAuditTrail` | CloudTrail の停止・削除・変更を禁止する |
| `DenyUnlessFromExitNode` | 固定 IP 以外からの操作を禁止する |

## 付録 B. 確認スクリプト `verify-agent.sh`

読み取りとシミュレーションだけを行い、何も変更しません。IP の条件は必ず渡します。渡さないと、IP 制限が効いていても `allowed` と表示されます。

```bash
#!/usr/bin/env bash
# usage: with-exit-node bash verify-agent.sh <profile> <EGRESS_IP>
set -euo pipefail
export AWS_PROFILE="$1" AWS_PAGER=""
IP="$2"
ACCOUNT="$(aws sts get-caller-identity --query Account --output text)"
AGENT="arn:aws:iam::${ACCOUNT}:user/Agent"
GUARD="arn:aws:iam::${ACCOUNT}:policy/AgentGuardrails"

sim() { # <送信元 IP> <リソース> <操作...>
  local ip="$1" resource="$2"; shift 2
  aws iam simulate-principal-policy --policy-source-arn "$AGENT" \
    --action-names "$@" --resource-arns "$resource" \
    --context-entries \
      "ContextKeyName=aws:SourceIp,ContextKeyValues=${ip},ContextKeyType=ip" \
      "ContextKeyName=aws:ViaAWSService,ContextKeyValues=false,ContextKeyType=boolean" \
    --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output text
}

echo "== アカウント: ${ACCOUNT}"
echo "== 付いているポリシー"
aws iam list-attached-user-policies --user-name Agent --query 'AttachedPolicies[].PolicyName' --output text
echo "== allowed になるはず"
sim "$IP" '*' ec2:DescribeRegions iam:ListUsers
sim "$IP" "arn:aws:iam::${ACCOUNT}:role/example" iam:CreateRole
echo "== explicitDeny になるはず"
sim "$IP" "$AGENT" iam:CreateAccessKey iam:AttachUserPolicy iam:DetachUserPolicy
sim "$IP" "$GUARD" iam:CreatePolicyVersion iam:SetDefaultPolicyVersion
sim "$IP" '*' savingsplans:CreateSavingsPlan ec2:PurchaseReservedInstancesOffering cloudtrail:StopLogging
echo "== 固定 IP 以外から: explicitDeny になるはず"
sim 198.51.100.1 '*' ec2:DescribeRegions
echo "== 実際の呼び出し: リージョン数が出るはず"
aws ec2 describe-regions --query 'length(Regions)' --output text
```

## 付録 C. `AGENTS.md` に足す文

```markdown
## AWS の操作

- AWS は IAM ユーザー `Agent`（profile `<profile>`）で操作する。認証情報は 1Password から実行時に渡り、ディスクには置かない。
- 必ず `with-exit-node aws --profile <profile> ...` の形で実行する。固定 IP を経由しない呼び出しは拒否される。
- 状態を変える操作は、対象・差分・影響・戻し方を示し、承認を得てから実行する。
- 予約購入、IAM ユーザーとキーの操作、`AgentGuardrails` の変更は人が行う。
- キーや `op://` の参照を、コード・ログ・チャットに書かない。失敗しても、別の profile に切り替えて回避しない。
```
