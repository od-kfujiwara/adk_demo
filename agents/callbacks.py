import os

import psycopg2
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_response import LlmResponse

model_call_count = 0

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://adk_user:adk_password@localhost:5432/adk_sessions"
)


def save_token_usage_to_db(
    event_id: str,
    app_name: str,
    user_id: str,
    session_id: str,
    user_message: str | None,
    ai_response: str | None,
    input_tokens: int,
    thoughts_tokens: int,
    output_tokens: int,
    total_tokens: int,
) -> None:
    """トークン使用量をデータベースに保存"""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        insert_query = """
            INSERT INTO token_usage (
                event_id, app_name, user_id, session_id,
                user_message, ai_response,
                input_tokens, thoughts_tokens, output_tokens, total_tokens
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """

        cur.execute(
            insert_query,
            (
                event_id,
                app_name,
                user_id,
                session_id,
                user_message,
                ai_response,
                input_tokens,
                thoughts_tokens,
                output_tokens,
                total_tokens,
            ),
        )

        conn.commit()
        cur.close()
        conn.close()

        print(f"✅ DB保存成功: event_id={event_id}")

    except psycopg2.Error as e:
        print(f"❌ DB保存エラー: {e}")
        # 記録処理の失敗で会話を中断しない。


async def get_token(
    callback_context: CallbackContext, llm_response: LlmResponse
) -> LlmResponse | None:
    """モデルが呼ばれるたびにカウントを増やす"""
    global model_call_count

    if llm_response and hasattr(llm_response, "usage_metadata"):
        usage = llm_response.usage_metadata
        if usage and hasattr(usage, "total_token_count"):
            model_call_count += 1

    return None


async def log_token_usage(callback_context: CallbackContext) -> None:
    """
    エージェントの処理完了後にトークン使用量とイベント情報をログ出力するコールバック関数
    """
    global model_call_count

    session = getattr(callback_context, "session", None)

    if not session or not getattr(session, "events", None):
        return

    if model_call_count == 0:
        return

    print("=" * 80)

    ai_events = []
    for event in reversed(session.events):
        if (
            hasattr(event, "content")
            and hasattr(event.content, "role")
            and event.content.role == "model"
        ):
            ai_events.append(event)
            if len(ai_events) >= model_call_count:
                break

    # AI応答イベントを古い順に並び替え（最初に呼ばれたものから順に表示）
    ai_events.reverse()

    if not ai_events:
        model_call_count = 0
        return

    for idx, ai_event in enumerate(ai_events, 1):
        # このAI応答の直前のユーザーメッセージを探す
        user_event = None
        ai_event_found = False
        for event in reversed(session.events):
            if event.id == ai_event.id:
                ai_event_found = True
                continue
            if (
                ai_event_found
                and hasattr(event, "content")
                and hasattr(event.content, "role")
                and event.content.role == "user"
            ):
                user_event = event
                break

        event_id = ai_event.id
        app_name = session.app_name
        user_id = session.user_id
        session_id = session.id
        user_message = (
            user_event.content.parts[0].text
            if user_event and user_event.content.parts
            else None
        )
        ai_response = ai_event.content.parts[0].text if ai_event.content.parts else None

        usage = ai_event.usage_metadata
        input_tokens = usage.prompt_token_count if usage else 0
        thoughts_tokens = usage.thoughts_token_count if usage else 0
        output_tokens = usage.candidates_token_count if usage else 0
        total_tokens = usage.total_token_count if usage else 0

        save_token_usage_to_db(
            event_id=event_id,
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            user_message=user_message,
            ai_response=ai_response,
            input_tokens=input_tokens,
            thoughts_tokens=0,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
        )

        print(f"\n📊 イベント #{idx}/{model_call_count}:")
        print("=" * 80)
        print(f"🔑 event_id      : {event_id}")
        print(f"📱 app_name      : {app_name}")
        print(f"👤 user_id       : {user_id}")
        print(f"🔗 session_id    : {session_id}")
        print(f"💬 user_message  : {user_message}")
        print(f"🤖 ai_response   : {ai_response}")
        print(f"📥 input_tokens  : {input_tokens}")
        print(f"📥 thoughts_tokens  : {thoughts_tokens}")
        print(f"📤 output_tokens : {output_tokens}")
        print(f"📊 total_tokens  : {total_tokens}")
        print("=" * 80)

    model_call_count = 0
