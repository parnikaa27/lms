from fastmcp import FastMCP
from .services.jira_connector import JiraConnector
from .services.confluence_connector import ConfluenceConnector
from .services.rag_service import RAGService

app = FastMCP("Project Transition Assistant")

@app.tool
def search_confluence_pages(query: str) -> str:
    """Search Confluence pages for a query."""
    confluence = ConfluenceConnector()
    pages = confluence.search_pages(f'text ~ "{query}"')
    results = []
    for page in pages[:10]:
        results.append(f"Title: {page.get('title', '')}, URL: {page.get('url', '')}, ID: {page.get('id', '')}")
    return "\n".join(results)

@app.tool
def get_confluence_page_content(page_id: str) -> str:
    """Get content of a Confluence page."""
    confluence = ConfluenceConnector()
    return confluence.get_page_content(page_id)

@app.tool
def search_jira_issues(jql: str) -> str:
    """Search Jira issues using JQL."""
    jira = JiraConnector()
    issues = jira.search_issues(jql)
    results = []
    for issue in issues[:10]:
        fields = issue.get('fields', {})
        results.append(f"Key: {issue.get('key', '')}, Summary: {fields.get('summary', '')}, URL: {issue.get('self', '')}")
    return "\n".join(results)

@app.tool
def get_jira_issue_details(issue_key: str) -> str:
    """Get details of a Jira issue."""
    jira = JiraConnector()
    issue = jira.get_issue(issue_key)
    comments = jira.get_comments(issue_key)
    fields = issue.get('fields', {})
    content = f"Summary: {fields.get('summary', '')}\nDescription: {fields.get('description', '')}\nStatus: {fields.get('status', {}).get('name', '')}\nAssignee: {fields.get('assignee', {}).get('displayName', '')}\nComments: {'; '.join([c.get('body', '') for c in comments])}"
    return content

@app.tool
def embed_confluence_page(page_id: str) -> str:
    """Embed Confluence page into vector DB."""
    confluence = ConfluenceConnector()
    content = confluence.get_page_content(page_id)
    page = confluence.get_page(page_id)
    if content and page:
        metadata = {"source": "confluence", "page_id": page_id, "title": page.get('title', ''), "url": page.get('url', '')}
        rag = RAGService()
        rag.add_texts([content], [metadata])
        return "Embedded successfully"
    return "Failed to embed"

@app.tool
def semantic_search(query: str) -> str:
    """Perform semantic search."""
    rag = RAGService()
    docs = rag.similarity_search(query, k=5)
    results = []
    for doc in docs:
        results.append(f"Content: {doc.page_content[:500]}...\nMetadata: {doc.metadata}")
    return "\n\n".join(results)

if __name__ == "__main__":
    app.run()