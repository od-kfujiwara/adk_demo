ALTER TABLE token_usage
ADD COLUMN IF NOT EXISTS user_message TEXT;

ALTER TABLE token_usage
ADD COLUMN IF NOT EXISTS ai_response TEXT;

COMMENT ON COLUMN token_usage.user_message IS 'ユーザーの発話内容';
COMMENT ON COLUMN token_usage.ai_response IS 'AIの応答内容';
