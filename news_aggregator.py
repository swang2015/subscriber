#!/usr/bin/env python3
"""
Daily News Aggregator
Reads news from multiple websites and summarizes into top 20 headlines
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import json
from collections import Counter
import re
from urllib.parse import urlparse
import time

class NewsAggregator:
    def __init__(self, websites):
        """
        Initialize the news aggregator with a list of websites
        
        Args:
            websites: List of dictionaries containing 'url' and 'name' keys
        """
        self.websites = websites
        self.headlines = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def fetch_rss_feed(self, url):
        """Fetch and parse RSS feed"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'xml')
            
            items = soup.find_all('item')
            headlines = []
            
            for item in items[:20]:  # Limit to 20 items per feed
                title = item.find('title')
                link = item.find('link')
                pub_date = item.find('pubDate')
                description = item.find('description')
                
                if title:
                    headline = {
                        'title': title.get_text(strip=True),
                        'link': link.get_text(strip=True) if link else url,
                        'date': pub_date.get_text(strip=True) if pub_date else '',
                        'description': description.get_text(strip=True) if description else '',
                        'source': urlparse(url).netloc
                    }
                    headlines.append(headline)
            
            return headlines
        except Exception as e:
            print(f"Error fetching RSS feed from {url}: {str(e)}")
            return []
    
    def fetch_article_details(self, url):
        """Fetch additional details from individual article page"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to find the first paragraph or abstract
            # Common patterns for article abstracts
            abstract = ''
            
            # Try meta description first
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                abstract = meta_desc['content']
            
            # If no meta description, try to find first paragraph in article
            if not abstract:
                article_content = soup.find('article') or soup.find('main') or soup.find('div', class_='content')
                if article_content:
                    # Find first substantial paragraph
                    paragraphs = article_content.find_all('p')
                    for p in paragraphs:
                        text = p.get_text(strip=True)
                        if len(text) > 100:  # Only use substantial paragraphs
                            abstract = text[:300] + '...' if len(text) > 300 else text
                            break
            
            return abstract
        except Exception as e:
            return ''
    
    def fetch_html_page(self, url, selectors, pages=1, fetch_details=False):
        """
        Fetch and parse HTML page using CSS selectors
        
        Args:
            url: Website URL
            selectors: Dict with 'title', 'link', 'container', and 'description' CSS selectors
            pages: Number of pages to fetch (for pagination)
            fetch_details: Whether to fetch additional details from individual article pages
        """
        all_headlines = []
        
        for page_num in range(1, pages + 1):
            # Construct page URL
            if page_num == 1:
                page_url = url
            else:
                # Add page parameter to URL
                separator = '&' if '?' in url else '?'
                page_url = f"{url}{separator}p={page_num}"
            
            try:
                print(f"   📄 Fetching page {page_num}/{pages}...")
                response = requests.get(page_url, headers=self.headers, timeout=10)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                
                headlines = []
                containers = soup.select(selectors.get('container', 'article'))
                
                if not containers:
                    print(f"   ⚠️  No content found on page {page_num}")
                    break
                
                for container in containers:
                    title_elem = container.select_one(selectors.get('title', 'h2'))
                    link_elem = container.select_one(selectors.get('link', 'a'))
                    desc_elem = container.select_one(selectors.get('description', 'p')) if selectors.get('description') else None
                    date_elem = container.select_one(selectors.get('date', 'time')) if selectors.get('date') else None
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = link_elem.get('href', '') if link_elem else ''
                        
                        # Make relative URLs absolute
                        if link and not link.startswith('http'):
                            base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
                            link = base_url + link if link.startswith('/') else base_url + '/' + link
                        
                        # Get description/abstract
                        description = ''
                        if desc_elem:
                            description = desc_elem.get_text(strip=True)
                        
                        # If no description and fetch_details is True, fetch from article page
                        if not description and fetch_details and link:
                            time.sleep(0.5)  # Small delay to avoid rate limiting
                            description = self.fetch_article_details(link)
                        
                        # Get date
                        date = datetime.now().strftime('%Y-%m-%d')
                        if date_elem:
                            date = date_elem.get_text(strip=True)
                        
                        if title and len(title) > 5:  # Filter out very short titles
                            headline = {
                                'title': title,
                                'link': link or page_url,
                                'date': date,
                                'description': description,
                                'source': urlparse(url).netloc
                            }
                            headlines.append(headline)
                
                print(f"      Found {len(headlines)} headlines on page {page_num}")
                all_headlines.extend(headlines)
                
                # Small delay between pages to avoid rate limiting
                if page_num < pages:
                    time.sleep(1)
                
            except Exception as e:
                print(f"   ❌ Error fetching page {page_num} from {page_url}: {str(e)}")
                break
        
        return all_headlines
    
    def aggregate_news(self):
        """Aggregate news from all configured websites"""
        print(f"🗞️  Fetching news from {len(self.websites)} sources...")
        print("=" * 60)
        
        for site in self.websites:
            print(f"\n📰 Fetching from {site['name']}...")
            
            if site.get('type') == 'rss':
                headlines = self.fetch_rss_feed(site['url'])
            else:
                pages = site.get('pages', 1)
                fetch_details = site.get('fetch_details', False)
                headlines = self.fetch_html_page(site['url'], site.get('selectors', {}), pages, fetch_details)
            
            print(f"   ✅ Total found: {len(headlines)} headlines")
            self.headlines.extend(headlines)
        
        print(f"\n✅ Total headlines collected: {len(self.headlines)}")
        return self.headlines
    
    def remove_duplicates(self):
        """Remove duplicate headlines based on title similarity"""
        seen_titles = set()
        unique_headlines = []
        
        for headline in self.headlines:
            # Normalize title for comparison
            normalized = re.sub(r'[^\w\s]', '', headline['title'].lower())
            normalized = ' '.join(normalized.split())
            
            if normalized not in seen_titles and len(normalized) > 20:
                seen_titles.add(normalized)
                unique_headlines.append(headline)
        
        self.headlines = unique_headlines
        print(f"📊 Unique headlines after deduplication: {len(self.headlines)}")
    
    def score_headlines(self):
        """Score headlines based on relevance and recency"""
        # Extract keywords from all headlines
        all_words = []
        for headline in self.headlines:
            words = re.findall(r'\b[A-Z][a-z]+\b', headline['title'])
            all_words.extend(words)
        
        # Count word frequency
        word_freq = Counter(all_words)
        common_words = set([word for word, count in word_freq.most_common(50)])
        
        # Score each headline
        for headline in self.headlines:
            score = 0
            
            # Score based on keyword overlap
            title_words = set(re.findall(r'\b[A-Z][a-z]+\b', headline['title']))
            score += len(title_words.intersection(common_words)) * 2
            
            # Bonus for longer titles (more informative)
            score += min(len(headline['title']) / 20, 5)
            
            # Bonus for having description
            if headline['description']:
                score += 3
            
            headline['score'] = score
    
    def get_top_headlines(self, n=20):
        """Get top N headlines based on scoring"""
        self.remove_duplicates()
        self.score_headlines()
        
        # Sort by score
        sorted_headlines = sorted(self.headlines, key=lambda x: x['score'], reverse=True)
        
        return sorted_headlines[:n]
    
    def format_output(self, headlines, output_format='text'):
        """Format headlines for output"""
        if output_format == 'json':
            return json.dumps(headlines, indent=2, ensure_ascii=False)
        
        elif output_format == 'html':
            html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily News Summary - {datetime.now().strftime('%B %d, %Y')}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; border-bottom: 3px solid #007bff; padding-bottom: 10px; }}
        .date {{ color: #666; font-size: 14px; margin-bottom: 30px; }}
        .headline {{ background: white; padding: 20px; margin-bottom: 15px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .headline-number {{ color: #007bff; font-weight: bold; font-size: 18px; }}
        .headline-title {{ font-size: 18px; color: #333; margin: 10px 0; }}
        .headline-source {{ color: #666; font-size: 12px; text-transform: uppercase; }}
        .headline-link {{ color: #007bff; text-decoration: none; }}
        .headline-link:hover {{ text-decoration: underline; }}
        .description {{ color: #666; font-size: 14px; margin-top: 10px; line-height: 1.5; }}
    </style>
</head>
<body>
    <h1>📰 Top 20 Daily News Headlines</h1>
    <div class="date">{datetime.now().strftime('%A, %B %d, %Y')}</div>
"""
            for i, headline in enumerate(headlines, 1):
                desc = f'<div class="description">{headline["description"][:200]}...</div>' if headline.get('description') else ''
                html += f"""
    <div class="headline">
        <span class="headline-number">#{i}</span>
        <div class="headline-title">{headline['title']}</div>
        <div class="headline-source">Source: {headline['source']}</div>
        {desc}
        <a href="{headline['link']}" class="headline-link" target="_blank">Read more →</a>
    </div>
"""
            html += """
</body>
</html>
"""
            return html
        
        else:  # text format
            output = f"\n{'='*60}\n"
            output += f"📰 TOP 20 DAILY NEWS HEADLINES\n"
            output += f"{datetime.now().strftime('%A, %B %d, %Y')}\n"
            output += f"{'='*60}\n\n"
            
            for i, headline in enumerate(headlines, 1):
                output += f"{i}. {headline['title']}\n"
                output += f"   Source: {headline['source']}\n"
                if headline.get('description'):
                    desc = headline['description'][:150] + '...' if len(headline['description']) > 150 else headline['description']
                    output += f"   {desc}\n"
                output += f"   Link: {headline['link']}\n\n"
            
            return output
    
    def save_to_file(self, content, filename, format='text'):
        """Save output to file"""
        extension = {'text': 'txt', 'json': 'json', 'html': 'html'}
        filepath = f"{filename}.{extension.get(format, 'txt')}"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"\n💾 Saved to: {filepath}")
        return filepath


def main():
    # Load configuration from config.json
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        websites = config.get('websites', [])
        settings = config.get('settings', {})
        num_headlines = settings.get('num_headlines', 20)
        output_formats = settings.get('output_formats', ['text', 'html', 'json'])
        
        print(f"📋 Loaded {len(websites)} news sources from config.json")
        
    except FileNotFoundError:
        print("❌ Error: config.json not found. Please create a config.json file.")
        print("   See README.md for configuration examples.")
        exit(1)
    
    # Initialize aggregator
    aggregator = NewsAggregator(websites)
    
    # Fetch news
    aggregator.aggregate_news()
    
    # Get top N headlines based on config
    top_headlines = aggregator.get_top_headlines(n=num_headlines)
    
    # Generate outputs
    print("\n" + "="*60)
    print("📊 GENERATING REPORTS...")
    print("="*60)
    
    timestamp = datetime.now().strftime('%Y%m%d')
    
    # Generate outputs based on config
    for format_type in output_formats:
        output = aggregator.format_output(top_headlines, format_type)
        if format_type == 'text':
            print(output)
        aggregator.save_to_file(output, f'news_summary_{timestamp}', format_type)
    
    print("\n✨ Done! Check the generated files.")


if __name__ == '__main__':
    main()
