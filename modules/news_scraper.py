"""
News Scraping Module
Multi-source news aggregation from Finviz, Google News, MarketWatch, and Investing.com
"""
from bs4 import BeautifulSoup
import requests
import streamlit as st
from datetime import datetime

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except:
    FEEDPARSER_AVAILABLE = False


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def scrape_finviz_news(ticker: str, max_news: int = 10):
    """
    Scrape latest news from Finviz
    Returns: List of dicts with {date, time, title, link, source, content}
    """
    try:
        url = f"https://finviz.com/quote.ashx?t={ticker.upper()}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        news_table = soup.find('table', {'id': 'news-table'})
        
        if not news_table:
            return []
        
        news_list = []
        current_date = None
        
        for row in news_table.find_all('tr')[:max_news]:
            td_timestamp = row.find('td', {'align': 'right', 'width': '130'})
            td_content = row.find('td', {'align': 'left'})
            
            if not td_timestamp or not td_content:
                continue
            
            # Parse timestamp
            timestamp_text = td_timestamp.get_text().strip()
            timestamp_parts = timestamp_text.split()
            
            if len(timestamp_parts) == 2:
                current_date = timestamp_parts[0]
                time_str = timestamp_parts[1]
            else:
                time_str = timestamp_parts[0]
            
            # Extract news info
            link_tag = td_content.find('a')
            if link_tag:
                title = link_tag.get_text().strip()
                link = link_tag.get('href', '')
                
                # Get source
                source_span = td_content.find('span', {'class': 'news-link-right'})
                source = source_span.get_text().strip() if source_span else 'Finviz'
                
                # Make link absolute
                if link and not link.startswith('http'):
                    link = 'https://finviz.com/' + link
                
                # Fetch article content for sentiment analysis
                content = fetch_article_content(link)
                
                news_list.append({
                    'Date': current_date,
                    'Time': time_str,
                    'Source': source,
                    'Title': title,
                    'Link': link,
                    'Content': content
                })
        
        return news_list
    
    except Exception as e:
        st.warning(f"Could not fetch Finviz news for {ticker}: {str(e)[:100]}")
        return []


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def scrape_google_news(ticker: str, max_news: int = 10):
    """
    Scrape latest news from Google News using RSS
    Returns: List of dicts with {date, time, title, link, source, content}
    """
    if not FEEDPARSER_AVAILABLE:
        st.warning("feedparser not installed. Run: pip install feedparser --break-system-packages")
        return []
    
    try:
        # Google News RSS feed for stock ticker
        query = f"{ticker} stock"
        rss_url = f"https://news.google.com/rss/search?q={query.replace(' ', '+')}&hl=en-US&gl=US&ceid=US:en"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(rss_url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse RSS feed
        feed = feedparser.parse(response.content)
        
        if not feed.entries:
            return []
        
        news_list = []
        
        for entry in feed.entries[:max_news]:
            # Parse timestamp
            published = entry.get('published_parsed', None)
            if published:
                dt = datetime(*published[:6])
                date_str = dt.strftime('%b-%d-%y')
                time_str = dt.strftime('%I:%M%p')
            else:
                date_str = 'Today'
                time_str = 'N/A'
            
            # Extract info
            title = entry.get('title', 'No title')
            link = entry.get('link', '#')
            
            # Extract source from title (Google News format: "Title - Source")
            source = 'Google News'
            if ' - ' in title:
                parts = title.rsplit(' - ', 1)
                if len(parts) == 2:
                    title = parts[0]
                    source = parts[1]
            
            # Fetch article content for sentiment analysis
            content = fetch_article_content(link)
            
            news_list.append({
                'Date': date_str,
                'Time': time_str,
                'Source': source,
                'Title': title,
                'Link': link,
                'Content': content
            })
        
        return news_list
    
    except Exception as e:
        st.warning(f"Could not fetch Google News for {ticker}: {str(e)[:100]}")
        return []


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def scrape_marketwatch_news(ticker: str, max_news: int = 10):
    """
    Scrape latest news from MarketWatch
    Returns: List of dicts with {date, time, title, link, source, content}
    """
    try:
        url = f"https://www.marketwatch.com/investing/stock/{ticker.lower()}?mod=search_symbol"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        news_list = []
        
        # MarketWatch uses different selectors for news articles
        articles = soup.find_all('div', class_='article__content', limit=max_news)
        
        if not articles:
            # Try alternative selector
            articles = soup.find_all('div', class_='element--article', limit=max_news)
        
        for article in articles:
            try:
                # Extract title and link
                headline = article.find('h3', class_='article__headline') or article.find('a', class_='link')
                if not headline:
                    continue
                
                link_tag = headline.find('a') if headline.name != 'a' else headline
                if not link_tag:
                    continue
                
                title = link_tag.get_text().strip()
                link = link_tag.get('href', '')
                
                # Make link absolute
                if link and not link.startswith('http'):
                    link = 'https://www.marketwatch.com' + link
                
                # Extract timestamp
                time_elem = article.find('span', class_='article__timestamp') or article.find('time')
                if time_elem:
                    time_text = time_elem.get_text().strip()
                    # Simple date parsing
                    date_str = 'Today'
                    time_str = time_text
                else:
                    date_str = 'Today'
                    time_str = 'N/A'
                
                # Fetch article content for sentiment analysis
                content = fetch_article_content(link)
                
                news_list.append({
                    'Date': date_str,
                    'Time': time_str,
                    'Source': 'MarketWatch',
                    'Title': title,
                    'Link': link,
                    'Content': content
                })
            except:
                continue
        
        return news_list[:max_news]
    
    except Exception as e:
        st.warning(f"Could not fetch MarketWatch news for {ticker}: {str(e)[:100]}")
        return []


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def scrape_investing_news(ticker: str, max_news: int = 10):
    """
    Scrape latest news from Investing.com
    Returns: List of dicts with {date, time, title, link, source, content}
    """
    try:
        # Investing.com uses a different URL structure
        # This is a simplified version - actual ticker mapping may be needed
        url = f"https://www.investing.com/search/?q={ticker.upper()}&tab=news"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        news_list = []
        
        # Investing.com news articles
        articles = soup.find_all('article', class_='js-article-item', limit=max_news)
        
        if not articles:
            # Try alternative selector
            articles = soup.find_all('div', class_='largeTitle', limit=max_news)
        
        for article in articles:
            try:
                # Extract title and link
                title_elem = article.find('a', class_='title') or article.find('a')
                if not title_elem:
                    continue
                
                title = title_elem.get_text().strip()
                link = title_elem.get('href', '')
                
                # Make link absolute
                if link and not link.startswith('http'):
                    link = 'https://www.investing.com' + link
                
                # Extract timestamp
                time_elem = article.find('span', class_='date') or article.find('time')
                if time_elem:
                    time_text = time_elem.get_text().strip()
                    date_str = 'Today'
                    time_str = time_text
                else:
                    date_str = 'Today'
                    time_str = 'N/A'
                
                # Fetch article content for sentiment analysis
                content = fetch_article_content(link)
                
                news_list.append({
                    'Date': date_str,
                    'Time': time_str,
                    'Source': 'Investing.com',
                    'Title': title,
                    'Link': link,
                    'Content': content
                })
            except:
                continue
        
        return news_list[:max_news]
    
    except Exception as e:
        st.warning(f"Could not fetch Investing.com news for {ticker}: {str(e)[:100]}")
        return []


@st.cache_data(ttl=1800)  # Cache for 30 minutes
def fetch_article_content(url: str, max_length: int = 2000):
    """
    Fetch and extract article content from URL for sentiment analysis
    
    Args:
        url: Article URL
        max_length: Maximum content length to extract
    
    Returns:
        Extracted text content or empty string
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()
        
        # Try to find article content - common patterns
        content = None
        
        # Try various article selectors
        selectors = [
            'article',
            {'class': 'article-body'},
            {'class': 'article-content'},
            {'class': 'story-body'},
            {'class': 'post-content'},
            {'id': 'article-body'},
            'div[itemprop="articleBody"]',
            '.content-body',
        ]
        
        for selector in selectors:
            if isinstance(selector, dict):
                content = soup.find('div', selector) or soup.find('article', selector)
            else:
                content = soup.select_one(selector)
            
            if content:
                break
        
        # If no article content found, get all paragraphs
        if not content:
            paragraphs = soup.find_all('p')
            text = ' '.join([p.get_text().strip() for p in paragraphs])
        else:
            text = content.get_text()
        
        # Clean and truncate
        text = ' '.join(text.split())  # Remove extra whitespace
        text = text[:max_length]
        
        return text
    
    except Exception:
        return ""


def get_news_from_source(ticker: str, source: str, max_news: int = 10):
    """
    Unified function to get news from selected source
    
    Args:
        ticker: Stock ticker symbol
        source: News source ('Finviz', 'Google News', 'MarketWatch', 'Investing.com')
        max_news: Maximum number of news items to fetch
    
    Returns:
        List of news items
    """
    if source == "Finviz":
        return scrape_finviz_news(ticker, max_news)
    elif source == "Google News":
        return scrape_google_news(ticker, max_news)
    elif source == "MarketWatch":
        return scrape_marketwatch_news(ticker, max_news)
    elif source == "Investing.com":
        return scrape_investing_news(ticker, max_news)
    else:
        return []

