# 業務データ統合・加工CLI 設計仕様書（構造化版）

## 1. 処理フロー（Mermaidシーケンス図）
```mermaid
sequenceDiagram
    participant CLI as Presentation (CLI)
    participant App as Application (Service)
    participant Infra as Infrastructure (Repo)
    CLI->>App: 入力データ(ConsoleInput)を渡す
    App->>Infra: 外部マスタ読込要求
    Infra-->>App: MasterConfigを返却
    App->>App: 業務チェック・変換・文字連結
    App->>Infra: 一時JSON出力＆保存ディレクトリへ移動要求
    Infra-->>App: 保存先Pathを返却
    App-->>CLI: 実行結果(ProcessResult)を返却
```

## 2. 機能仕様表

| 機能名 | 入力 | 処理概要 | 出力・異常系 |
| :--- | :--- | :--- | :--- |
| **コンソール入力** | 引数または対話入力（4項目） | 担当者名・案件コード・対象日・優先度を受付 | `ConsoleInput` / 不正形式時は終了 |
| **外部読込** | `DEFAULT_CONFIG_PATH` | JSONから部署コード・プレフィックス・しきい値取得 | `MasterConfig` / 未存在時は `ERR_CONFIG_NOT_FOUND` |
| **業務チェック** | `ConsoleInput`, `MasterConfig` | 1. `urgent` かつ閾値 `< 50` 判定<br>2. 案件コード先頭 `NG` 判定 | 違反時は `ERR_THRESHOLD_TOO_LOW` または `ERR_FORBIDDEN_CASE_CODE` |
| **変換・連結** | 検証済みデータ | コード大文字化、日付ハイフン除去、ラベル変換、ID・サマリー生成 | `ProcessedRecord` |
| **出力・移動** | `ProcessedRecord` | 一時JSON書出後、`ARCHIVE_OUTPUT_DIR` を作成して移動 | 最終保存先 `Path` |

## 3. 受け入れテスト基準（Given-When-Then）
- **正常系（通常案件）：**
  - Given: 優先度 `normal`、案件コード `abc123`、対象日 `2026-12-06`、マスタ閾値 `30`
  - When: CLIを実行する
  - Then: 管理ID `PRJ-DEV-ABC123-20261206` を含むJSONが `output/` 配下に移動される
- **異常系（至急案件の閾値不足）：**
  - Given: 優先度 `urgent`、マスタ閾値 `49`
  - When: CLIを実行する
  - Then: `ERR_THRESHOLD_TOO_LOW` が表示され、ファイルは作成されない
- **異常系（禁止案件コード）：**
  - Given: 案件コード `NG999`
  - When: CLIを実行する
  - Then: `ERR_FORBIDDEN_CASE_CODE` が表示され、ファイルは作成されない
