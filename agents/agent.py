from google.adk.agents import Agent
from google.adk.apps import App

from agents.callbacks import TokenUsagePlugin
from agents.coffee_agent.agent import coffee_agent
from agents.general_agent.agent import general_agent
from agents.tea_agent.agent import tea_agent

root_agent = Agent(
    name="root_agent",
    description="専門エージェントに相談しながら、飲み物や一般の質問に答える案内人",
    model="gemini-3.5-flash-lite",
    instruction="""
    あなたは会話の窓口となる案内人です。追加質問はこれまでの会話を踏まえて解釈してください。
    コーヒーは coffee_agent、紅茶は tea_agent、それ以外の質問や祝日の確認は general_agent に相談してください。
    複数の分野にまたがる質問には、必要な専門家にそれぞれ相談してください。
    専門家への依頼には、何を調べてほしいかと、回答に必要な会話の背景を含めてください。
    専門家の結果を踏まえ、最終回答はあなた自身がユーザーに伝えてください。
    """.strip(),
    sub_agents=[coffee_agent, tea_agent, general_agent],
)

app = App(
    name="agents",
    root_agent=root_agent,
    plugins=[TokenUsagePlugin()],
)
