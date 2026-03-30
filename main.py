import time
from scraper import YahooFinanceScraper
from storage import NewsStorage

# Configure settings
POLL_INTERVAL_MINUTES = 1

def run_scraper_loop():
    scraper = YahooFinanceScraper()
    storage = NewsStorage()
    
    print(f"Starting Yahoo Finance News Scraper... polling every {POLL_INTERVAL_MINUTES} minutes.")
    
    try:
        while True:
            # Fetch news
            latest_news = scraper.fetch_latest_news()
            
            if latest_news:
                # Store news and check for new items
                new_items_count = storage.save_news(latest_news)
                
                if new_items_count > 0:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Success! {new_items_count} new news items added.")
                else:
                    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] No new news items found.")
            else:
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Failed to fetch news. Retrying in next cycle.")
            
            # Sleep for the configured interval
            time.sleep(POLL_INTERVAL_MINUTES * 60)
            
    except KeyboardInterrupt:
        print("\nStopping Yahoo Finance News Scraper. Bye!")

if __name__ == "__main__":
    run_scraper_loop()
