from atlassian import Confluence
from typing import List, Dict, Any
import os

class ConfluenceConnector:
    def __init__(self):
        self.url = os.getenv("ATLASSIAN_DOMAIN")
        self.username = os.getenv("ATLASSIAN_EMAIL")
        self.password = os.getenv("CONFLUENCE_API_TOKEN")
        self.confluence = Confluence(url=self.url, username=self.username, password=self.password)

    def search_pages(self, cql: str) -> List[Dict[str, Any]]:
        try:
            result = self.confluence.cql(cql)
            return result.get('results', [])
        except Exception as e:
            print(f"Error searching pages: {e}")
            return []

    def get_page(self, page_id: str) -> Dict[str, Any]:
        try:
            return self.confluence.get_page_by_id(page_id, expand='body.storage,version,space')
        except Exception as e:
            print(f"Error getting page {page_id}: {e}")
            return {}

    def get_page_content(self, page_id: str) -> str:
        page = self.get_page(page_id)
        if page:
            return page.get('body', {}).get('storage', {}).get('value', '')
        return ''

    def get_child_pages(self, page_id: str) -> List[Dict[str, Any]]:
        try:
            return self.confluence.get_child_pages(page_id)
        except Exception as e:
            print(f"Error getting child pages for {page_id}: {e}")
            return []

    def get_page_attachments(self, page_id: str) -> List[Dict[str, Any]]:
        try:
            return self.confluence.get_attachments_from_content(page_id)
        except Exception as e:
            print(f"Error getting attachments for {page_id}: {e}")
            return []