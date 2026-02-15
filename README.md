# Daily News Aggregator

A Python script that reads daily news from multiple websites and summarizes them into the top 20 headlines.

## Features

✅ **Smart Ranking** - Articles scored by relevance and quality using keyword frequency analysis  
✅ **Deduplication** - Removes similar/duplicate headlines  
✅ **Multiple Formats** - Text, HTML, and JSON output  
✅ **Rate Limiting** - Automatic delays to avoid blocking  
✅ **Abstract Extraction** - Fetches summaries from individual article pages  
✅ **Pagination** - Reads multiple pages from news sites  
✅ **RSS & HTML Support** - Works with RSS feeds and web scraping  
✅ **Configurable** - Easy JSON configuration file

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Script

```bash
python news_aggregator.py
```

### 3. View Results

The script generates 3 files with today's date:
- `news_summary_YYYYMMDD.txt` - Plain text format
- `news_summary_YYYYMMDD.html` - Beautiful HTML format (open in browser)
- `news_summary_YYYYMMDD.json` - JSON format for further processing

## Current Configuration

The script is currently configured to:
- Fetch from **Hugging Face Community Blog** (trending articles)
- Read **5 pages** of articles (approximately 80-100 articles)
- Extract **titles and abstracts** from individual article pages
- Generate **top 20 headlines** based on scoring algorithm

## How It Works

1. **Fetching**: Retrieves news from RSS feeds or web pages with pagination support
2. **Abstract Extraction**: Optionally visits individual article pages to extract descriptions
3. **Deduplication**: Removes duplicate headlines using text normalization and similarity
4. **Scoring**: Ranks headlines based on:
   - **Keyword frequency** across all sources (most important factor)
   - **Title length** and informativeness
   - **Presence of descriptions/abstracts**
5. **Selection**: Picks top N headlines (default: 20)
6. **Formatting**: Generates multiple output formats (text, HTML, JSON)

### Scoring Algorithm Explained

The relevance ranking uses a multi-factor scoring system:

1. **Keyword Overlap Score** (+2 points per trending word)
   - Extracts capitalized words from all headlines
   - Identifies top 50 most common words (trending topics)
   - Headlines with more trending keywords rank higher
   
2. **Title Length Bonus** (up to +5 points)
   - Longer titles are more informative: `length / 20` (capped at 5)
   
3. **Description Bonus** (+3 points)
   - Articles with abstracts/descriptions get extra points

**Example:** An article titled "Fine-Tuning LLM with Hugging Face" might score:
- 7 trending keywords × 2 = 14 points
- 85 chars / 20 = 4.25 points
- Has description = 3 points
- **Total: 21.25 points**

## Configuration

### Basic Configuration

Edit `config.json` to customize news sources:

```json
{
  "websites": [
    {
      "name": "Your News Source",
      "url": "https://example.com/news",
      "type": "rss",              // "rss" or "html"
      "pages": 5,                 // for HTML sources with pagination
      "fetch_details": true       // fetch abstracts from individual pages
    }
  ],
  "settings": {
    "num_headlines": 20,
    "output_formats": ["text", "html", "json"],
    "remove_duplicates": true,
    "score_headlines": true
  }
}
```

### RSS Feed Sources

For RSS feeds (simplest option):

```json
{
  "name": "BBC News",
  "url": "http://feeds.bbci.co.uk/news/rss.xml",
  "type": "rss"
}
```

### HTML Scraping Sources

For websites without RSS feeds:

```json
{
  "name": "Example Site",
  "url": "https://example.com/news",
  "type": "html",
  "pages": 3,                    // number of pages to fetch
  "fetch_details": true,         // visit each article for abstract
  "selectors": {
    "container": "article.news-item",
    "title": "h2.headline",
    "link": "a.read-more",
    "description": "p.summary",  // optional
    "date": "time"               // optional
  }
}
```

### Adjusting Settings

Change the number of headlines or output formats in `config.json`:

```json
"settings": {
  "num_headlines": 50,           // get top 50 instead of 20
  "output_formats": ["html"]     // only generate HTML
}
```

## Output Format

Each headline in the output includes:

- **Title** - Article headline
- **Source** - Website domain
- **Date** - Publication date (if available)
- **Description** - Abstract or first paragraph
- **Link** - Direct URL to the article

### HTML Output Preview

The HTML output provides a beautiful, readable format with:
- Clean, modern design
- Numbered headlines
- Source attribution
- Clickable "Read more" links
- Responsive layout

## Example Use Cases

### Technology News Aggregator
```json
{
  "websites": [
    {"name": "Hacker News", "url": "https://news.ycombinator.com/rss", "type": "rss"},
    {"name": "TechCrunch", "url": "https://techcrunch.com/feed/", "type": "rss"},
    {"name": "Hugging Face", "url": "https://huggingface.co/blog/community?sort=trending", "type": "html", "pages": 5}
  ]
}
```

### General News Aggregator
```json
{
  "websites": [
    {"name": "BBC News", "url": "http://feeds.bbci.co.uk/news/rss.xml", "type": "rss"},
    {"name": "Reuters", "url": "https://www.reuters.com/rssfeed/topNews", "type": "rss"},
    {"name": "The Guardian", "url": "https://www.theguardian.com/world/rss", "type": "rss"}
  ]
}
```

## Scheduling

### Run Daily Automatically

**macOS/Linux (using cron):**

1. Open crontab:
```bash
crontab -e
```

2. Add this line to run daily at 8 AM:
```bash
0 8 * * * cd /path/to/subscriber && python3 news_aggregator.py
```

**Windows (using Task Scheduler):**

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to Daily at desired time
4. Set action to run `python news_aggregator.py`
5. Set start directory to the project folder

## Requirements

- Python 3.7+
- Internet connection
- Dependencies:
  - `requests` - HTTP library
  - `beautifulsoup4` - HTML parsing
  - `lxml` - XML/HTML parser

## Troubleshooting

### Rate Limiting
If you encounter "429 Too Many Requests" errors:
- The script includes automatic delays between requests
- Reduce the number of pages in `config.json`
- Increase the `time.sleep()` values in the code

### Missing Abstracts
If abstracts aren't being extracted:
- Set `"fetch_details": true` in config
- Check that the article pages are accessible
- Note: This increases scraping time significantly

### No Headlines Found
If no headlines are collected:
- Verify the URL is accessible in your browser
- Check that CSS selectors match the page structure
- Try using RSS feeds instead of HTML scraping

## Advanced Usage

### Command-Line Arguments
Modify the script to accept arguments:
```bash
python news_aggregator.py --config custom_config.json --output reports/
```

### Integration with Other Tools
The JSON output can be piped to other tools:
```bash
python news_aggregator.py
cat news_summary_*.json | jq '.[] | .title'
```

### Email Summaries
Combine with email tools to send daily digests:
```bash
python news_aggregator.py && mail -s "Daily News" user@example.com < news_summary_*.txt
```

## License

MIT License - Feel free to use and modify as needed.
