# uvproject

3層アーキテクチャを学ぶための最小限の挨拶CLIサンプルです。

```bash
uv run python -m uvproject --name Aki
```

`--name` を省略すると、対話形式で名前を入力できます。表示例:

```text
こんにちは、Akiさん！
```

プレゼンテーション層が入力を受け取り、アプリケーション層のユースケースを呼び出します。
ユースケースは `application/ports.py` のインターフェースを通じて挨拶テンプレートを取得し、
インフラストラクチャ層が設定値を提供します。層間のデータ型は `schemas/`、共有設定は
`constants/settings.py` にあります。

## チェック

```bash
uv run ruff check .
uv run lint-imports
uv run pytest
```
