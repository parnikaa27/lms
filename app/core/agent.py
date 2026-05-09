from langchain.agents import initialize_agent, AgentType
from langchain_openai import ChatOpenAI
from ..tools.langchain_tools import (
    SearchConfluenceTool,
    GetConfluencePageContentTool,
    SearchJiraIssuesTool,
    GetJiraIssueDetailsTool,
    EmbedConfluencePageTool,
    SemanticSearchTool
)
from typing import List
import os

class AIAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=float(os.getenv("TEMPERATURE", 0.1)),
            max_tokens=int(os.getenv("MAX_TOKENS", 4096))
        )
        self.tools = [
            SearchConfluenceTool(),
            GetConfluencePageContentTool(),
            SearchJiraIssuesTool(),
            GetJiraIssueDetailsTool(),
            EmbedConfluencePageTool(),
            SemanticSearchTool()
        ]
        self.agent = initialize_agent(
            self.tools,
            self.llm,
            agent=AgentType.OPENAI_FUNCTIONS,
            verbose=True
        )

    def run(self, query: str) -> str:
        try:
            response = self.agent.run(query)
            return response
        except Exception as e:
            return f"Error: {str(e)}"