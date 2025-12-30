import feedparser
from datetime import datetime, timedelta
from dateutil import parser
import time

def fetch_feeds(feeds_list):
    """
    Fetches and filters articles from a list of RSS feeds.
    Returns a list of dictionaries containing article data.
    """
    articles = []
    cutoff_date = datetime.now().astimezone() - timedelta(days=3)
    
    for feed_info in feeds_list:
        url = feed_info.get("url")
        source_name = feed_info.get("name")
        
        if not url:
            continue
            
        try:
            feed = feedparser.parse(url)
            
            for entry in feed.entries:
                # Parse publication date
                published = None
                if 'published' in entry:
                    published = parser.parse(entry.published)
                elif 'updated' in entry:
                    published = parser.parse(entry.updated)
                
                if published:
                    # Ensure timezone awareness for comparison
                    if published.tzinfo is None:
                        published = published.astimezone()
                    
                    if published > cutoff_date:
                        articles.append({
                            "source": source_name,
                            "title": entry.title,
                            "link": entry.link,
                            "published": published.isoformat(),
                            "summary": entry.get("summary", "") or entry.get("description", "")
                        })
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            continue
            
    return articles
