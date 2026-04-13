from agno.agent import Agent
from agno.db.postgres import PostgresDb
from agno.models.google import Gemini
from agno.os import AgentOS
from agno.tools.mcp import MCPTools
from os import getenv
from know_base import get_user_kb

# Create your agents
agno= Agent(
    name="agno Web Research Agent",
    model=Gemini(id="gemini-2.5-flash"),
    tools=[MCPTools('https://docs.agno.com/')],
    description="you are agno website research agent, answer the users question using agno documentation only",
    markdown=True
)

