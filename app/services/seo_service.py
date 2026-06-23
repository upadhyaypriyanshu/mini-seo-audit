"""SEO audit service for analyzing URLs."""
import requests
from typing import Dict, Any, Optional, Tuple
from bs4 import BeautifulSoup


class SEOService:
    """Service for performing SEO audits on URLs."""
    
    def __init__(self):
        """Initialize the SEO service."""
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    def fetch_page(self, url: str) -> Tuple[Optional[requests.Response], Optional[str]]:
        """
        Fetch a page and return the response and error message.
        
        Returns:
            Tuple of (response, error_message). One will be None.
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response, None
        except requests.exceptions.Timeout:
            return None, "Request timed out (10 seconds)"
        except requests.exceptions.ConnectionError:
            return None, "Connection error - could not reach the URL"
        except requests.exceptions.HTTPError as e:
            return None, f"HTTP Error: {e.response.status_code} {e.response.reason}"
        except Exception as e:
            return None, f"Error fetching URL: {str(e)}"
    
    def extract_page_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title from HTML."""
        title = soup.find("title")
        return title.text.strip() if title else None
    
    def extract_meta_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract meta description from HTML."""
        meta_desc = soup.find("meta", attrs={"name": "description"})
        return meta_desc.get("content") if meta_desc else None
    
    def count_h1_tags(self, soup: BeautifulSoup) -> int:
        """Count H1 tags in HTML."""
        h1_tags = soup.find_all("h1")
        return len(h1_tags)
    
    def count_words(self, soup: BeautifulSoup) -> int:
        """Count words in page content."""
        # Remove script and style tags
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text()
        words = text.split()
        return len(words)
    
    def audit_url(self, url: str) -> Dict[str, Any]:
        """
        Run a complete audit on a URL.
        
        Returns dictionary with:
        - title
        - meta_description
        - h1_count
        - word_count
        - status_code
        - error_message (if any)
        """
        response, error_message = self.fetch_page(url)
        
        if error_message:
            return {
                "title": None,
                "meta_description": None,
                "h1_count": None,
                "word_count": None,
                "status_code": None,
                "error_message": error_message,
            }
        
        try:
            soup = BeautifulSoup(response.content, "html.parser")
            
            title = self.extract_page_title(soup)
            meta_description = self.extract_meta_description(soup)
            h1_count = self.count_h1_tags(soup)
            word_count = self.count_words(soup)
            status_code = response.status_code
            
            return {
                "title": title,
                "meta_description": meta_description,
                "h1_count": h1_count,
                "word_count": word_count,
                "status_code": status_code,
                "error_message": None,
            }
        except Exception as e:
            return {
                "title": None,
                "meta_description": None,
                "h1_count": None,
                "word_count": None,
                "status_code": response.status_code if response else None,
                "error_message": f"Error parsing page: {str(e)}",
            }
