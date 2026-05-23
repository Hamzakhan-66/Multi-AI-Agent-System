import warnings
warnings.filterwarnings("ignore")
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
# pyrefly: ignore [missing-import]
from tavily import TavilyClient
import os
from rich import print
from dotenv import load_dotenv
load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """
    Search the web for recent and reliable information on a topic.
    Returns titles, URLs and snippets.
    """

    results = tavily_client.search(
        query=query,
        max_results=5
    )

    out = []

    for r in results['results']:
        out.append(
            f"""
Title: {r['title']}
URL: {r['url']}
Snippet: {r['content'][:300]}
"""
        )

    return "\n--------\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """
    Scrape and return clean text content from a given URL.
    """

    try:
        resp = requests.get(
            url,
            timeout=8,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup([
            'script',
            'style',
            'header',
            'footer',
            'nav',
            'aside'
        ]):
            tag.decompose()

        text = soup.get_text(
            strip=True,
            separator="\n\n"
        )

        return text[:3000]

    except Exception as e:
        return f"Error scraping URL: {str(e)}"