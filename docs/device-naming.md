---
title: "端末名の付け方"
updated_at: 2026-12-21
---

# 端末名の付け方

iPhone などの端末名は「所属の略称 + 半角スペース + 製品名」にする。

- 形: `<所属の略称> <製品名>`（例: `XX iPhone Duo`）
- 所属は、その端末を使う会社・案件の略称にする。個人の端末は個人を表す略称にする。
- 製品名は Apple などの正式な製品名を使い、型番（`iPhone19,4` など）は使わない。
- 所属と端末の対応はこの repo に書かない。端末名そのものと、各作業リポジトリが持つ。

## 変更のしかた

USB でつないだ iOS 端末は、Mac から libimobiledevice の `idevicename` で名前を変えられる。端末側の操作は要らない。

```bash
idevicename -u <UDID> "<所属の略称> <製品名>"
```

UDID は `idevice_id -l` か `xcrun devicectl list devices` で確かめる。変更後は `idevicename -u <UDID>` で読み戻して確かめる。
