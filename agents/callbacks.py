import asyncio
import os

import psycopg2
from google.adk.agents.invocation_context import InvocationContext
from google.adk.plugins import BasePlugin
from google.adk.sessions import DatabaseSessionService
from google.genai import types

DEFAULT_DATABASE_URL = "postgresql://adk_user:adk_password@localhost:5432/adk_sessions"


def message_text(content: types.Content | None) -> str:
    return (
        "".join(
            part.text
            for part in (content.parts or [])
            if part.text and not part.thought
        ).strip()
        if content
        else ""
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
        conn = psycopg2.connect(os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL))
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


class TokenUsagePlugin(BasePlugin):
    def __init__(self) -> None:
        super().__init__(name="token_usage")

    async def after_run_callback(
        self, *, invocation_context: InvocationContext
    ) -> None:
        await asyncio.to_thread(self.log_token_usage, invocation_context)

    @staticmethod
    def log_token_usage(ctx: InvocationContext) -> None:
        session = ctx.session
        user_message = message_text(ctx.user_content) or None
        save_to_db = isinstance(ctx.session_service, DatabaseSessionService)
        events = [
            (event, usage)
            for event in session.events
            if event.invocation_id == ctx.invocation_id
            and (usage := event.usage_metadata) is not None
        ]
        reported_totals = [
            count
            for _, usage in events
            if (count := usage.total_token_count) is not None
        ]
        log_blocks = [f"{'=' * 64}\nトークン使用量 | invocation_id={ctx.invocation_id}"]
        for index, (event, usage) in enumerate(events, 1):
            ai_response = message_text(event.content) or None
            input_tokens = usage.prompt_token_count or 0
            thoughts_tokens = usage.thoughts_token_count or 0
            output_tokens = usage.candidates_token_count or 0
            total_tokens = usage.total_token_count or 0

            if save_to_db:
                save_token_usage_to_db(
                    event_id=event.id,
                    app_name=session.app_name,
                    user_id=session.user_id,
                    session_id=session.id,
                    user_message=user_message,
                    ai_response=ai_response,
                    input_tokens=input_tokens,
                    thoughts_tokens=thoughts_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                )

            log_blocks.append(
                f"{'-' * 64}\n"
                f"📊 イベント #{index}/{len(events)}: {event.author}\n"
                f"🔑 event_id      : {event.id}\n"
                f"🔑 invocation_id : {event.invocation_id}\n"
                f"📱 app_name      : {session.app_name}\n"
                f"👤 user_id       : {session.user_id}\n"
                f"🔗 session_id    : {session.id}\n"
                f"💬 user_message  : {user_message}\n"
                f"🤖 ai_response   : {ai_response}\n"
                f"📥 input_tokens  : {input_tokens}\n"
                f"📥 thoughts_tokens: {thoughts_tokens}\n"
                f"📤 output_tokens : {output_tokens}\n"
                f"📊 total_tokens  : {total_tokens}"
            )

        total = f"{sum(reported_totals):,}" if reported_totals else "未報告"
        log_blocks.append(
            f"{'-' * 64}\n"
            "📊 ターン集計\n"
            f"  invocation_id   : {ctx.invocation_id}\n"
            f"  使用量記録件数  : {len(events):,}\n"
            f"  合計の報告件数  : {len(reported_totals):,} / {len(events):,}\n"
            f"  合計トークン数  : {total}"
        )
        log_blocks.append("=" * 64)
        print("\n" + "\n".join(log_blocks) + "\n", end="")
