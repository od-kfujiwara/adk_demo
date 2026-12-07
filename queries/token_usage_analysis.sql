-- トークン使用量分析用のSQLクエリサンプル

-- 全体のトークン使用量サマリー（使用量を記録したイベントとターン）
SELECT
    COUNT(*) AS usage_event_count,
    COUNT(DISTINCT (t.app_name, t.user_id, t.session_id, e.invocation_id)) AS turn_count,
    SUM(input_tokens) AS total_input_tokens,
    SUM(output_tokens) AS total_output_tokens,
    SUM(thoughts_tokens) AS total_thoughts_tokens,
    SUM(total_tokens) AS total_tokens,
    AVG(input_tokens) AS avg_input_tokens_per_event,
    AVG(output_tokens) AS avg_output_tokens_per_event,
    AVG(total_tokens) AS avg_total_tokens_per_event
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id);

-- 質問ターンごとのトークン使用量（ルートと専門エージェントを合算）
SELECT
    t.app_name,
    t.user_id,
    t.session_id,
    e.invocation_id,
    MIN(e.timestamp) AS first_usage_at,
    COUNT(*) AS usage_event_count,
    SUM(t.input_tokens) AS input_tokens,
    SUM(t.output_tokens) AS output_tokens,
    SUM(t.thoughts_tokens) AS thoughts_tokens,
    SUM(t.total_tokens) AS total_tokens
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
GROUP BY t.app_name, t.user_id, t.session_id, e.invocation_id
ORDER BY first_usage_at DESC;

-- エージェントごとのトークン使用量
SELECT
    e.event_data->>'author' AS agent_name,
    COUNT(*) AS usage_event_count,
    SUM(input_tokens) AS total_input,
    SUM(output_tokens) AS total_output,
    SUM(total_tokens) AS total,
    AVG(total_tokens) AS avg_tokens_per_event
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
GROUP BY agent_name
ORDER BY total DESC;

-- 日別のトークン使用量
SELECT
    DATE(e.timestamp) AS date,
    COUNT(*) AS usage_event_count,
    SUM(total_tokens) AS daily_total_tokens,
    AVG(total_tokens) AS avg_tokens_per_event
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
GROUP BY date
ORDER BY date DESC;

-- 時間帯別のトークン使用量（1時間ごと）
SELECT
    DATE_TRUNC('hour', e.timestamp) AS hour,
    COUNT(*) AS usage_event_count,
    SUM(total_tokens) AS hourly_total_tokens
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
GROUP BY hour
ORDER BY hour DESC;

-- セッションごとのトークン使用量（上位10件）
SELECT
    t.app_name,
    t.user_id,
    t.session_id,
    COUNT(*) AS usage_event_count,
    COUNT(DISTINCT e.invocation_id) AS turn_count,
    SUM(total_tokens) AS session_total_tokens,
    MIN(e.timestamp) AS first_usage_at,
    MAX(e.timestamp) AS last_usage_at
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
GROUP BY t.app_name, t.user_id, t.session_id
ORDER BY session_total_tokens DESC
LIMIT 10;

-- ユーザーごとのトークン使用量
SELECT
    user_id,
    COUNT(*) AS usage_event_count,
    SUM(total_tokens) AS user_total_tokens,
    AVG(total_tokens) AS avg_tokens_per_event
FROM token_usage
GROUP BY user_id
ORDER BY user_total_tokens DESC;

-- 最近のトークン使用履歴（上位20件）
SELECT
    t.event_id,
    e.invocation_id,
    e.timestamp,
    e.event_data->>'author' AS agent_name,
    t.session_id,
    input_tokens,
    output_tokens,
    thoughts_tokens,
    total_tokens
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
ORDER BY e.timestamp DESC
LIMIT 20;

-- 平均より大幅に多いトークンを使用したイベントを検出
WITH stats AS (
    SELECT
        AVG(total_tokens) AS avg_tokens,
        STDDEV(total_tokens) AS stddev_tokens
    FROM token_usage
)
SELECT
    t.event_id,
    e.timestamp,
    e.event_data->>'author' AS agent_name,
    t.session_id,
    t.total_tokens,
    s.avg_tokens,
    ROUND((t.total_tokens - s.avg_tokens) / NULLIF(s.stddev_tokens, 0), 2) AS z_score
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
CROSS JOIN stats s
WHERE t.total_tokens > s.avg_tokens + (2 * s.stddev_tokens)
ORDER BY t.total_tokens DESC;

-- 直近1時間のトークン使用量推移（5分ごと）
SELECT
    DATE_BIN(INTERVAL '5 minutes', e.timestamp, TIMESTAMP '2000-01-01') AS time_bucket,
    COUNT(*) AS usage_event_count,
    SUM(total_tokens) AS total_tokens,
    AVG(total_tokens) AS avg_tokens
FROM token_usage t
JOIN events e ON (e.id, e.app_name, e.user_id, e.session_id)
    = (t.event_id, t.app_name, t.user_id, t.session_id)
WHERE e.timestamp >= NOW() - INTERVAL '1 hour'
GROUP BY time_bucket
ORDER BY time_bucket DESC;
