# uvproject

担当者の入力と外部マスタを検証・加工し、処理結果をJSONアーカイブに保存するCLIです。
プレゼンテーション、アプリケーション、インフラストラクチャの3層に分離しています。

## 実行

```bash
uv run python -m uvproject \
  --operator "山田太郎" \
  --case-code ABC123 \
  --target-date 2026-12-06 \
  --priority normal
```

各引数を省略すると対話形式で入力します。外部マスタは
[samples/master.json](samples/master.json) から読み込み、結果は `output/` に保存します。
マスタJSONには `department_code`、`id_prefix`、`threshold` を指定してください。

`urgent` は基準しきい値50以上が必要です。また、案件コードが `NG` で始まる場合は
処理できません。

## テストと品質チェック

```bash
uv run ruff check .
uv run lint-imports
uv run pytest
```
