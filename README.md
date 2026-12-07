## 概要

Google Agent Development Kit (ADK)を使用したマルチエージェントのデモプロジェクトです。

## 機能

- ルートエージェントが会話を担当し、質問に応じてコーヒー専門・紅茶専門・一般のエージェントに相談します。必要なら複数の専門家に相談し、結果をまとめて回答します
- 各会話のトークン数（input/output/total）をリアルタイムでログ出力します
- PostgreSQLに会話履歴とトークン数を自動保存します

## セットアップ

### 1. 依存パッケージのインストール

```bash
uv sync
```

### 2. 環境変数の設定

`.env`ファイルを作成し、Google API Keyを設定してください。

```
GOOGLE_API_KEY=your_api_key_here
DATABASE_URL=postgresql://adk_user:adk_password@localhost:5432/adk_sessions
```

### 3. PostgreSQLの起動

Docker Composeを使ってPostgreSQLコンテナを起動します。

```bash
docker compose up -d
```


### 4. マイグレーション（初回のみ）

トークン使用量テーブルは ADK の `events` テーブルを参照します。
そのため、先にADK Web を起動し、空のセッションを作成してからマイグレーションを実行してください。

```bash
uv run python scripts/run_migration.py
```

## 使用方法

### ADK Webの起動

```bash
uv run adk web --session_service_uri postgresql+asyncpg://adk_user:adk_password@localhost:5432/adk_sessions --log_level info
```

### バッチ実行

CSVファイルから質問を読み込んで一括処理できます。

```bash
uv run -m batch.run_agent_sample
```
