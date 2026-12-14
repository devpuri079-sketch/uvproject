# uvproject

業務データを検証・加工し、結果をJSONアーカイブとして保存するCLIツールです。

## 実行

```bash
uv run python -m uvproject \
  --operator "山田太郎" \
  --case-code ABC123 \
  --target-date 2026-12-06 \
  --priority normal
```

各業務データ引数を省略すると、対話形式で入力できます。外部マスタの既定値は
[samples/master.json](samples/master.json) です。保存先は `output/` で、必要に応じて
`--config` と `--output-dir` で変更できます。

マスタJSONには `department_code`、`id_prefix`、`threshold` を指定します。
`urgent` を指定する場合、しきい値は50以上である必要があります。案件コードが
`TEST` で始まる場合は処理できません。

## テスト

```bash
uv run pytest
```
