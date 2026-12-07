from typing import Literal, TypedDict

from google.adk.agents import Agent, Context
from google.adk.apps import App
from google.adk.events import Event
from google.adk.workflow import DEFAULT_ROUTE, START, Workflow

from agents.callbacks import ConversationPlugin, message_text
from agents.coffee_agent.agent import coffee_agent
from agents.general_agent.agent import general_agent
from agents.tea_agent.agent import tea_agent

CLASSIFIER_NAME = "classify_drink"
HISTORY_LIMIT = 12
REPLY_AUTHORS = {"root_agent", coffee_agent.name, tea_agent.name, general_agent.name}


class DrinkClassification(TypedDict):
    category: Literal["coffee", "tea", "general"]


def conversation_input(ctx: Context) -> str:
    history: list[str] = []
    for event in reversed(ctx.session.events):
        if event.invocation_id == ctx.invocation_id:
            continue
        if event.author == "user" and not event.node_info.path:
            speaker = "ユーザー"
        elif (
            event.author in REPLY_AUTHORS
            and event.content
            and event.content.role == "model"
            and event.is_final_response()
        ):
            speaker = "案内人"
        else:
            continue
        if text := message_text(event.content):
            history.append(f"{speaker}: {text}")
            if len(history) >= HISTORY_LIMIT:
                break

    question = message_text(ctx.user_content)
    return "\n".join([*reversed(history), f"ユーザー: {question}"])


classifier = Agent(
    name=CLASSIFIER_NAME,
    model="gemini-3.5-flash-lite",
    instruction=(
        "会話の流れを踏まえて、最後のユーザー発言を分類してください。"
        "コーヒーは coffee、紅茶は tea、それ以外や一般的な飲み物の質問は general です。"
    ),
    output_schema=DrinkClassification,
)


def route_to_specialist(ctx: Context, node_input: DrinkClassification) -> Event:
    ctx.route = node_input["category"]
    return Event(output=conversation_input(ctx))


root_agent = Workflow(
    name="root_agent",
    description="飲み物の質問を分類し、対応する専門エージェントに振り分けます",
    edges=[
        (START, conversation_input, classifier, route_to_specialist),
        (
            route_to_specialist,
            {
                "coffee": coffee_agent,
                "tea": tea_agent,
                "general": general_agent,
                DEFAULT_ROUTE: general_agent,
            },
        ),
    ],
)

app = App(
    name="agents",
    root_agent=root_agent,
    plugins=[ConversationPlugin(classifier_name=CLASSIFIER_NAME)],
)
