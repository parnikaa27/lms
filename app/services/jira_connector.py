from atlassian import Jira
from typing import List, Dict, Any
import os

class JiraConnector:
    def __init__(self):
        self.url = os.getenv("ATLASSIAN_DOMAIN")
        self.username = os.getenv("ATLASSIAN_EMAIL")
        self.password = os.getenv("JIRA_API_TOKEN")
        self.jira = Jira(url=self.url, username=self.username, password=self.password)

    def search_issues(self, jql: str) -> List[Dict[str, Any]]:
        try:
            result = self.jira.jql(jql)
            return result.get('issues', [])
        except Exception as e:
            print(f"Error searching issues: {e}")
            return []

    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        try:
            return self.jira.issue(issue_key)
        except Exception as e:
            print(f"Error getting issue {issue_key}: {e}")
            return {}

    def get_comments(self, issue_key: str) -> List[Dict[str, Any]]:
        try:
            return self.jira.issue_get_comments(issue_key).get('comments', [])
        except Exception as e:
            print(f"Error getting comments for {issue_key}: {e}")
            return []

    def get_linked_issues(self, issue_key: str) -> List[Dict[str, Any]]:
        try:
            issue = self.get_issue(issue_key)
            links = issue.get('fields', {}).get('issuelinks', [])
            return links
        except Exception as e:
            print(f"Error getting linked issues for {issue_key}: {e}")
            return []