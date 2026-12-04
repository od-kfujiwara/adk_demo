from google.adk.agents import Agent

from agents.callbacks import get_token, log_token_usage
from agents.coffee_agent.agent import coffee_agent
from agents.general_agent.agent import general_agent
from agents.instruction import INSTRUCTION
from agents.tea_agent.agent import tea_agent

root_agent = Agent(
    name="root_agent",
    description="飲み物の案内人として、コーヒーや紅茶の専門エージェントに適切にルーティングします",
    model="gemini-3.5-flash-lite",
    instruction=INSTRUCTION,
    sub_agents=[coffee_agent, tea_agent, general_agent],
    after_agent_callback=log_token_usage,
    after_model_callback=get_token,
)
