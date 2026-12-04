CREATE TABLE IF NOT EXISTS token_usage (
    event_id VARCHAR(128) NOT NULL,
    app_name VARCHAR(128) NOT NULL,
    user_id VARCHAR(128) NOT NULL,
    session_id VARCHAR(128) NOT NULL,
    user_message TEXT,
    ai_response TEXT,
    input_tokens INT NOT NULL DEFAULT 0,
    thoughts_tokens INT NOT NULL DEFAULT 0,
    output_tokens INT NOT NULL DEFAULT 0,
    total_tokens INT NOT NULL DEFAULT 0,

    PRIMARY KEY (event_id, app_name, user_id, session_id),

    CONSTRAINT fk_events_composite
        FOREIGN KEY (event_id, app_name, user_id, session_id)
        REFERENCES events(id, app_name, user_id, session_id)
        ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_token_usage ON token_usage(user_id, session_id);

COMMENT ON TABLE token_usage IS 'トークン使用量とイベント情報を記録するテーブル';
COMMENT ON COLUMN token_usage.event_id IS 'eventsのid';
COMMENT ON COLUMN token_usage.app_name IS 'アプリ名';
COMMENT ON COLUMN token_usage.user_id IS 'ユーザID';
COMMENT ON COLUMN token_usage.session_id IS 'セッションID';
COMMENT ON COLUMN token_usage.user_message IS 'ユーザの発話内容';
COMMENT ON COLUMN token_usage.ai_response IS 'AIの応答内容';
COMMENT ON COLUMN token_usage.input_tokens IS '入力トークン数';
COMMENT ON COLUMN token_usage.thoughts_tokens IS '内部推論トークン数';
COMMENT ON COLUMN token_usage.output_tokens IS '出力トークン数';
COMMENT ON COLUMN token_usage.total_tokens IS '合計トークン数';
