# Daily News Aggregator

A Python script that reads daily news from multiple websites and summarizes them into the top 20 headlines.

## Features

- 📰 Aggregates news from multiple RSS feeds and websites
- 🎯 Intelligently scores and ranks headlines
- 🔄 Removes duplicate headlines
- 📊 Exports in multiple formats (Text, HTML, JSON)
- ⚙️ Configurable via JSON config file
- 🚀 Easy to extend with new news sources

## Installation

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the script directly:

```bash
python news_aggregator.py
```

This will:
- Fetch news from all configured sources
- Rank and score headlines
- Generate top 20 headlines
- Save output in text, HTML, and JSON formats

### Configuration

Edit `config.json` to add or modify news sources:

```json
{
  "websites": [
    {
      "name": "Source Name",
      "url": "https://example.com/rss",
      "type": "rss"
    }
  ]
}
```

### Output Files

The script generates three files with timestamp:
- `news_summary_YYYYMMDD.txt` - Plain text format
- `news_summary_YYYYMMDD.html` - Beautiful HTML format (open in browser)
- `news_summary_YYYYMMDD.json` - JSON format for further processing

## Supported Sources

Currently configured sources:
- BBC News
- Reuters
- The Guardian
- NPR News
- TechCrunch
- Hacker News
- CNN
- New York Times

## How It Works

1. **Fetching**: Retrieves news from RSS feeds or web pages
2. **Deduplication**: Removes duplicate headlines using text similarity
3. **Scoring**: Ranks headlines based on:
   - Keyword frequency across all sources
   - Title length and informativeness
   - Presence of descriptions
4. **Selection**: Picks top 20 headlines
5. **Formatting**: Generates multiple output formats

## Customization

### Adding HTML-based Sources

For websites without RSS feeds, you can scrape HTML:

```python
{
    'name': 'Example Site',
    'url': 'https://example.com',
    'type': 'html',
    'selectors': {
        'container': 'article.news-item',
        'title': 'h2.headline',
        'link': 'a.read-more'
    }
}
```

### Adjusting Number of Headlines

Modify the `n` parameter in the script:

```python
top_headlines = aggregator.get_top_headlines(n=20)  # Change to desired number
```

## Scheduling

### On macOS/Linux (using cron)

Add to crontab to run daily at 8 AM:

```bash
crontab -e
```

Add line:
```
0 8 * * * cd /path/to/subscriber && python news_aggregator.py
```

### On Windows (using Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger to Daily at desired time
4. Set action to run `python news_aggregator.py`

## Requirements

- Python 3.7+
- Internet connection
- Dependencies listed in `requirements.txt`

## License

MIT License - Feel free to use and modify as needed.
