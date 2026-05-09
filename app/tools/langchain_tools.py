from langchain.tools import BaseTool
from ..services.jira_connector import JiraConnector
from ..services.confluence_connector import ConfluenceConnector
from ..services.rag_service import RAGService
from typing import Any

class SearchConfluenceTool(BaseTool):
    name = "search_confluence"
    description = "Search Confluence pages for a given query. Input: query string."

    def _run(self, query: str) -> str:
        confluence = ConfluenceConnector()
        pages = confluence.search_pages(f'text ~ "{query}"')
        results = []
        for page in pages[:10]:  # limit
            results.append(f"Title: {page.get('title', '')}, URL: {page.get('url', '')}, ID: {page.get('id', '')}")
        return "\n".join(results)

class GetConfluencePageContentTool(BaseTool):
    name = "get_confluence_page_content"
    description = "Get the content of a Confluence page by page ID. Input: page_id."

    def _run(self, page_id: str) -> str:
        confluence = ConfluenceConnector()
        return confluence.get_page_content(page_id)

class SearchJiraIssuesTool(BaseTool):
    name = "search_jira_issues"
    description = "Search Jira issues using JQL. Input: JQL query."

    def _run(self, jql: str) -> str:
        jira = JiraConnector()
        issues = jira.search_issues(jql)
        results = []
        for issue in issues[:10]:
            fields = issue.get('fields', {})
            results.append(f"Key: {issue.get('key', '')}, Summary: {fields.get('summary', '')}, URL: {issue.get('self', '')}")
        return "\n".join(results)

class GetJiraIssueDetailsTool(BaseTool):
    name = "get_jira_issue_details"
    description = "Get details of a Jira issue by issue key. Input: issue_key."

    def _run(self, issue_key: str) -> str:
        jira = JiraConnector()
        issue = jira.get_issue(issue_key)
        comments = jira.get_comments(issue_key)
        fields = issue.get('fields', {})
        content = f"Summary: {fields.get('summary', '')}\nDescription: {fields.get('description', '')}\nStatus: {fields.get('status', {}).get('name', '')}\nAssignee: {fields.get('assignee', {}).get('displayName', '')}\nComments: {'; '.join([c.get('body', '') for c in comments])}"
        return content

class EmbedConfluencePageTool(BaseTool):
    name = "embed_confluence_page"
    description = "Embed a Confluence page content into the vector database. Input: page_id."

    def _run(self, page_id: str) -> str:
        confluence = ConfluenceConnector()
        content = confluence.get_page_content(page_id)
        page = confluence.get_page(page_id)
        if content and page:
            metadata = {"source": "confluence", "page_id": page_id, "title": page.get('title', ''), "url": page.get('url', '')}
            rag = RAGService()
            rag.add_texts([content], [metadata])
            return "Embedded successfully"
        return "Failed to embed"

class SemanticSearchTool(BaseTool):
    name = "semantic_search"
    description = "Perform semantic search in the vector database. Input: query string."

    def _run(self, query: str) -> str:
        rag = RAGService()
        docs = rag.similarity_search(query, k=5)
        results = []
        for doc in docs:
            results.append(f"Content: {doc.page_content[:500]}...\nMetadata: {doc.metadata}")
        return "\n\n".join(results)