# データベースマイグレーション

適用手順は[セットアップ](../README.md#セットアップ)を参照してください。

## ロールバック

`token_usage` テーブルと保存済みのトークン使用量を削除します。ADK の会話履歴は削除しません。

```bash
psql postgresql://adk_user:adk_password@localhost:5432/adk_sessions -f migrations/001_rollback.sql
```

## `token_usage` テーブル

AIモデルのトークン使用量とイベント情報を記録します。

| カラム名 | データ型 | 制約 | 説明 |
|---------|---------|------|------|
| event_id | VARCHAR(128) | NOT NULL, PK, FK | イベントID |
| app_name | VARCHAR(128) | NOT NULL, PK, FK | アプリケーション名 |
| user_id | VARCHAR(128) | NOT NULL, PK, FK | ユーザID |
| session_id | VARCHAR(128) | NOT NULL, PK, FK | セッションID |
| user_message | TEXT | | ユーザの発話内容 |
| ai_response | TEXT | | AIの応答内容 |
| input_tokens | INT | NOT NULL, DEFAULT 0 | 入力トークン数 |
| thoughts_tokens | INT | NOT NULL, DEFAULT 0 | 内部推論トークン数 |
| output_tokens | INT | NOT NULL, DEFAULT 0 | 出力トークン数 |
| total_tokens | INT | NOT NULL, DEFAULT 0 | 合計トークン数 |

### インデックス

- `idx_token_usage`: `user_id`、`session_id` での検索用
