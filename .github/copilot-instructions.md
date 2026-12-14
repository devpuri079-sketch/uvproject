# プロジェクト設計憲法（AIガードレール）

本プロジェクトは Python（`uv` 環境）を用いた3層アーキテクチャを採用する。
すべてのコード生成・修正において、以下のルールを厳守すること。

## 1. アーキテクチャと依存ルール（3層構造）
- `src/uvproject/presentation/`：CLIの引数・対話入力の受付のみ。ビジネスロジック禁止。
- `src/uvproject/application/`：ユースケースと業務ロジックの制御。外部I/Oの詳細を知らないこと。
- `src/uvproject/infrastructure/`：JSONファイルの読み書き・ディレクトリ移動の隔離層（腐敗防止層）。
- `src/uvproject/schemas/`：層間でやり取りするデータ型（Pydantic `BaseModel`）。
- **依存の方向：** `presentation` -> `application` -> `infrastructure`（逆方向・層飛び越しのimportは禁止）

## 2. お手本コードと受け皿の踏襲
- 定数・メッセージ・ファイルパスは必ず `src/uvproject/constants/` 配下に定義し、importして使うこと。
- 既存の `src/uvproject/constants/` および `src/uvproject/schemas/` の構造を基準として実装すること。

## 3. ズル禁止（Linter回避の禁止）
- `# noqa` や `type: ignore` によるLinter・型チェックエラーの回避・握りつぶしは厳禁。

## 4. 完了条件（自己検証ループ）
コードを変更した後は、必ず以下のコマンドをすべて実行し、エラーが0になるまで自己修正すること。
1. `uv run ruff check .`
2. `uv run lint-imports`
3. `uv run pytest`
