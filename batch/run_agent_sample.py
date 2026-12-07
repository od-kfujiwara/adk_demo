import asyncio
import csv

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.agent import app, root_agent
from agents.callbacks import message_text

load_dotenv()

CONCURRENCY_LIMIT = 5
semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)


async def run_question(qid: int, question: str) -> tuple[int, str, str]:
    async with semaphore:
        session_service = InMemorySessionService()
        session = await session_service.create_session(
            app_name="demo", user_id=f"user_{qid}"
        )

        runner = Runner(app=app, session_service=session_service, app_name="demo")

        content = types.Content(role="user", parts=[types.Part(text=question)])
        answer = ""
        async for event in runner.run_async(
            user_id=session.user_id,
            session_id=session.id,
            new_message=content,
        ):
            if (
                event.author == root_agent.name
                and event.is_final_response()
                and event.content
                and event.content.role == "model"
            ):
                answer = message_text(event.content) or answer
        return qid, question, answer


def read_questions() -> list[tuple[int, str]]:
    """CSVから質問の一覧を読み込む。"""
    with open("batch/questions.csv", newline="", encoding="utf-8") as qfile:
        reader = csv.DictReader(qfile)
        return [(int(row["id"]), row["question"]) for row in reader]


def write_answers(results: list[tuple[int, str, str]]) -> None:
    """回答の一覧をCSVに書き込む。"""
    with open("batch/answers.csv", "w", newline="", encoding="utf-8") as afile:
        writer = csv.writer(afile)
        writer.writerow(["id", "question", "answer"])
        for qid, ques, ans in results:
            writer.writerow([qid, ques, ans])


async def main() -> None:
    """質問を並列実行し、回答をCSVに保存する。"""
    questions = await asyncio.to_thread(read_questions)
    tasks = [run_question(qid, question) for qid, question in questions]
    results = await asyncio.gather(*tasks)
    await asyncio.to_thread(write_answers, results)


if __name__ == "__main__":
    asyncio.run(main())
