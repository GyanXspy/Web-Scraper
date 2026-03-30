import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

class YahooFinanceScraper:
    def __init__(self):
        # The specific stock market news webpage
        self.base_url = 'https://finance.yahoo.com/topic/stock-market-news/'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept-Language': 'en-US,en;q=0.9',
        }

    def _fetch_article_body(self, url):
        """Fetches the main body text from a news article."""
        if not url:
            return "No URL provided"
        # Ensure url is absolute
        if url.startswith('/'):
            url = 'https://finance.yahoo.com' + url
            
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return f"Failed to fetch content (Status: {response.status_code})"
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Yahoo Finance news articles typically store content in 'div' with class 'caas-body'
            article_body = soup.find('div', class_='caas-body')
            if not article_body:
                article_body = soup.find('article')
            
            if article_body:
                paragraphs = article_body.find_all('p')
                text = "\n".join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                return text if text else "Empty article content"
            
            return "Could not find article content structure"
        except Exception as e:
            return f"Error fetching body: {str(e)}"

    def fetch_latest_news(self, limit=10):
        """Crawls the Yahoo Finance stock market news page for articles."""
        try:
            print(f"Crawling website: {self.base_url}")
            response = requests.get(self.base_url, headers=self.headers, timeout=15)
            if response.status_code != 200:
                print(f"Failed to load page: {response.status_code}")
                return []

            soup = BeautifulSoup(response.content, 'html.parser')
            news_items = []
            
            # Find news story links - targeting common Yahoo Finance news container classes
            # They usually use 'a' tags with class 'subtle-link' or within 'h3' tags
            articles = soup.find_all(['h3', 'div'], class_=['stream-item', 'Mt(0)'])
            
            if not articles:
                # Fallback: look for any news-like links in the main stream
                articles = soup.find_all('a', class_='subtle-link')
            
            count = 0
            for art in articles:
                if count >= limit:
                    break
                    
                link_tag = art if art.name == 'a' else art.find('a')
                if not link_tag or not link_tag.get('href'):
                    continue
                
                href = link_tag.get('href')
                # Ignore relative paths that aren't news articles
                if not href.startswith('http') and not href.startswith('/news/'):
                    continue
                    
                full_link = href if href.startswith('http') else f"https://finance.yahoo.com{href}"
                title = link_tag.get_text().strip()
                
                # Get summary (usually in a sibling 'p' or 'div' tag)
                summary = ""
                parent = art.parent if art.name == 'a' else art
                summary_tag = parent.find('p')
                if summary_tag:
                    summary = summary_tag.get_text().strip()

                print(f"Found article: {title[:50]}...")
                
                # Fetch full body
                body = self._fetch_article_body(full_link)
                # Polite delay
                time.sleep(1.5)

                item = {
                    'title': title,
                    'body': body,
                    'link': full_link,
                    'published': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), # Page doesn't always have exact date in list
                    'summary': summary,
                    'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                news_items.append(item)
                count += 1
                
            return news_items
        except Exception as e:
            print(f"Error crawling website: {e}")
            return []
