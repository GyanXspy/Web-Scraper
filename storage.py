import json
import csv
import os
from datetime import datetime

class NewsStorage:
    def __init__(self, json_file='finance_news.json', csv_file='finance_news.csv'):
        self.json_file = json_file
        self.csv_file = csv_file
        self.seen_links = self._load_seen_links()

    def _load_seen_links(self):
        """Loads existing links from the JSON file to prevent duplicates."""
        if not os.path.exists(self.json_file):
            return set()
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return {item['link'] for item in data}
        except (json.JSONDecodeError, KeyError):
            return set()

    def save_news(self, news_items):
        """Saves only new news items to both JSON and CSV files."""
        new_items = [item for item in news_items if item['link'] not in self.seen_links]
        
        if not new_items:
            return 0

        # Update JSON
        existing_data = []
        if os.path.exists(self.json_file):
            try:
                with open(self.json_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
            except json.JSONDecodeError:
                pass
        
        updated_data = existing_data + new_items
        with open(self.json_file, 'w', encoding='utf-8') as f:
            json.dump(updated_data, f, indent=4, ensure_ascii=False)

        # Update CSV
        file_exists = os.path.exists(self.csv_file)
        # Fix: explicitly list the fields in the desired order
        keys = ['title', 'body', 'link', 'published', 'summary', 'scraped_at']
        
        with open(self.csv_file, 'a', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys, extrasaction='ignore')
            if not file_exists:
                writer.writeheader()
            writer.writerows(new_items)

        # Update cache
        for item in new_items:
            self.seen_links.add(item['link'])
        
        return len(new_items)
