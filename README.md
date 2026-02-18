# Web Scraper for Internal Websites

A Python-based web scraper that crawls websites and extracts structured content including headings, paragraphs, lists, and tables.

## Features

- **Automated Crawling**: Recursively crawls all pages within the same domain
- **Content Extraction**: Extracts headings (h1-h3), paragraphs, lists, and tables
- **Smart Filtering**: Removes navigation, headers, footers, and other non-content elements
- **Duplicate Prevention**: Normalizes URLs to avoid scraping the same page twice
- **Configurable**: Easy configuration for different websites and scraping limits

## Prerequisites

- Python 3.7+
- Chrome browser installed
- ChromeDriver (compatible with your Chrome version)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install ChromeDriver:
   - **macOS (Homebrew)**: `brew install chromedriver`
   - **Linux**: Download from [ChromeDriver downloads](https://chromedriver.chromium.org/downloads)
   - **Windows**: Download and add to PATH

## Configuration

Edit `config.py` to customize the scraper:

```python
BASE_URL = "https://your-internal-website.com"
START_URL = "https://your-internal-website.com/start-page"

# Maximum pages to scrape (None for unlimited)
MAX_PAGES = 100

# Delay between requests (seconds)
REQUEST_DELAY = 2

# Output file location
OUTPUT_FILE = "output/scraped_data.json"

# CSS selectors to ignore
IGNORE_SELECTORS = ['nav', 'header', 'footer', '.sidebar']
```

## Usage

### Basic Usage

1. Update `config.py` with your target website URL
2. Run the scraper:
```bash
python scraper.py
```

### Analyze Results

After scraping, analyze the collected data:
```bash
python analyze.py
```

## Project Structure

```
crawler git/
├── scraper.py          # Main scraper class
├── config.py           # Configuration settings
├── analyze.py          # Data analysis script
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── output/            # Output directory (created automatically)
    └── scraped_data.json
```

## Output Format

The scraper generates a JSON file with the following structure:

```json
{
  "pages": [
    {
      "url": "https://example.com/page",
      "title": "Page Title",
      "headings": {
        "h1": ["Heading 1"],
        "h2": ["Heading 2a", "Heading 2b"],
        "h3": ["Heading 3"]
      },
      "paragraphs": ["Paragraph text..."],
      "lists": {
        "ordered_lists": [{"items": ["Item 1", "Item 2"]}],
        "unordered_lists": [{"items": ["Bullet 1", "Bullet 2"]}]
      },
      "tables": [
        {
          "headers": ["Column 1", "Column 2"],
          "rows": [["Data 1", "Data 2"]]
        }
      ]
    }
  ]
}
```

## For Internal Websites

### Authentication
If your internal website requires authentication, you'll need to add login functionality to the scraper.

### Network Access
- Ensure you're on the correct network (VPN, corporate network, etc.)
- Verify you have permission to scrape the website
- Check firewall and proxy settings

### SSL Certificates
For internal sites with self-signed certificates, you may need to add:
```python
chrome_options.add_argument('--ignore-certificate-errors')
```

## Troubleshooting

**ChromeDriver not found:**
- Update the path in `scraper.py` line 37: `service = Service("/path/to/chromedriver")`

**Connection timeout:**
- Increase `REQUEST_DELAY` in `config.py`
- Check network connectivity

**No content extracted:**
- Adjust `IGNORE_SELECTORS` in `config.py`
- Website may require JavaScript rendering (already handled by Selenium)

## Legal & Ethical Considerations

- Ensure you have permission to scrape the target website
- Respect robots.txt
- Use appropriate delays between requests
- Only scrape internal websites you're authorized to access
- Handle sensitive data appropriately

## Performance Tips

- Set `MAX_PAGES` to limit scraping scope
- Increase `REQUEST_DELAY` to reduce server load
- Use `--headless` mode (already enabled) for faster execution
- Run during off-peak hours for internal websites

---

## Required Changes to Run on Internal Website

### 1. **Update config.py**

Change the URLs to your internal website:

```python
# Configuration settings for the scraper

BASE_URL = "https://your-internal-website.com"  # Change this
START_URL = "https://your-internal-website.com/start-page"  # Change this

# Selectors to ignore (navigation, sidebars, etc.)
IGNORE_SELECTORS = [
    'nav',
    'header',
    'footer',
    '.navigation',
    '.sidebar',
    '.menu',
    '.navbar',
    '#navigation',
    '#sidebar',
    '#menu',
    '.breadcrumb',
    '.social-links',
    '.cookie-notice'
]

# Maximum pages to scrape (set to None for unlimited)
MAX_PAGES = 10  # Start with small number for testing

# Delay between requests (seconds)
REQUEST_DELAY = 2

# Output file
OUTPUT_FILE = "output/scraped_data.json"
```

### 2. **Update ChromeDriver Path in scraper.py (Line 37)**

**Option A: Use automatic ChromeDriver management (Recommended)**

Replace line 37-38 in `setup_driver()` method:

```python
# OLD CODE (Line 37-38):
service = Service("/opt/homebrew/bin/chromedriver")
self.driver = webdriver.Chrome(service=service, options=chrome_options)

# NEW CODE:
self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
```

**Option B: Use your ChromeDriver path**

```python
# For macOS Homebrew:
service = Service("/opt/homebrew/bin/chromedriver")

# For macOS Intel:
service = Service("/usr/local/bin/chromedriver")

# For Linux:
service = Service("/usr/bin/chromedriver")

# For Windows:
service = Service("C:\\chromedriver\\chromedriver.exe")

self.driver = webdriver.Chrome(service=service, options=chrome_options)
```

### 3. **Add Authentication (if required)**

If your internal website requires login, add this method to the `NRSCScraper` class:

```python
import os

# Add to NRSCScraper class:
def login(self, username=None, password=None):
    """Login to internal website"""
    # Get credentials from environment variables
    username = username or os.getenv('SCRAPER_USERNAME')
    password = password or os.getenv('SCRAPER_PASSWORD')
    
    # Navigate to login page
    self.driver.get("https://your-internal-website.com/login")
    time.sleep(2)
    
    # Find and fill login form
    username_field = self.driver.find_element(By.ID, "username")  # Change selector
    password_field = self.driver.find_element(By.ID, "password")  # Change selector
    
    username_field.send_keys(username)
    password_field.send_keys(password)
    
    # Submit form
    login_button = self.driver.find_element(By.ID, "login-button")  # Change selector
    login_button.click()
    
    time.sleep(3)
    print("✓ Logged in successfully")
```

Then call it in `__init__` method after `setup_driver()`:

```python
def __init__(self):
    self.driver = None
    self.visited_urls: Set[str] = set()
    self.scraped_data: List[Dict] = []
    self.setup_driver()
    self.login()  # Add this line
```

Set environment variables before running:

```bash
export SCRAPER_USERNAME="your_username"
export SCRAPER_PASSWORD="your_password"
python scraper.py
```

### 4. **Add SSL Certificate Handling (if needed)**

For internal sites with self-signed certificates, add this line in `setup_driver()` method:

```python
def setup_driver(self):
    """Initialize Selenium WebDriver"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    chrome_options.add_argument('--ignore-certificate-errors')  # Add this line
    chrome_options.add_argument('--ignore-ssl-errors')  # Add this line
    
    # Rest of the code...
```

### 5. **Create Output Directory**

Add this method to the `NRSCScraper` class:

```python
def save_data(self):
    """Save scraped data to JSON file"""
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    output_data = {
        'pages': self.scraped_data,
        'total_pages': len(self.scraped_data),
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
    }
    
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Data saved to {OUTPUT_FILE}")
    print(f"✓ Total pages scraped: {len(self.scraped_data)}")
```

### 6. **Add Main Execution Block to scraper.py**

Add this at the end of `scraper.py`:

```python
def close(self):
    """Close the WebDriver"""
    if self.driver:
        self.driver.quit()
        print("✓ WebDriver closed")


if __name__ == "__main__":
    print("="*60)
    print("Web Scraper Started")
    print("="*60)
    print(f"Target: {BASE_URL}")
    print(f"Start URL: {START_URL}")
    print(f"Max Pages: {MAX_PAGES if MAX_PAGES else 'Unlimited'}")
    print("="*60)
    
    scraper = NRSCScraper()
    
    try:
        scraper.scrape_all_pages()
        scraper.save_data()
    except KeyboardInterrupt:
        print("\n\n⚠ Scraping interrupted by user")
        scraper.save_data()
    except Exception as e:
        print(f"\n\n❌ Error: {str(e)}")
    finally:
        scraper.close()
    
    print("\n" + "="*60)
    print("Scraping Complete")
    print("="*60)
```

### 7. **Add Error Handling for Network Issues**

Replace the `scrape_page()` method with this enhanced version:

```python
def scrape_page(self, url: str, retries=3) -> Dict:
    """Scrape a single page and extract all required content"""
    print(f"Scraping: {url}")
    
    for attempt in range(retries):
        try:
            # Load page with Selenium
            self.driver.set_page_load_timeout(30)
            self.driver.get(url)
            time.sleep(REQUEST_DELAY)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source and parse with BeautifulSoup
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'lxml')
            
            # Remove ignored elements
            self.remove_ignored_elements(soup)
            
            # Extract page title
            title = soup.title.string.strip() if soup.title else "No Title"
            
            # Extract all content
            page_data = {
                'url': url,
                'title': title,
                'headings': self.extract_headings(soup),
                'paragraphs': self.extract_paragraphs(soup),
                'lists': self.extract_lists(soup),
                'tables': self.extract_tables(soup)
            }
            
            # Get links for crawling
            links = self.get_page_links(soup, url)
            
            return page_data, links
            
        except Exception as e:
            print(f"  ⚠ Attempt {attempt + 1}/{retries} failed: {str(e)}")
            if attempt < retries - 1:
                time.sleep(5)
            else:
                print(f"  ❌ Failed to scrape {url} after {retries} attempts")
                return None, set()
```

### 8. **Test on Small Scale First**

Before running on full scale:

1. Set `MAX_PAGES = 5` in `config.py`
2. Run the scraper:
   ```bash
   python scraper.py
   ```
3. Check the output:
   ```bash
   python analyze.py
   ```
4. Verify the JSON structure:
   ```bash
   cat output/scraped_data.json | head -50
   ```
5. If everything works, gradually increase `MAX_PAGES` (10, 20, 50, 100, etc.)

---

## Complete Modified scraper.py Structure

Your final `scraper.py` should have this structure:

```python
import json
import time
import os
import re
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Set
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup, Comment
from config import *


class NRSCScraper:
    def __init__(self):
        # ... existing code ...
        self.setup_driver()
        # self.login()  # Uncomment if authentication needed
    
    def setup_driver(self):
        # ... existing code with SSL certificate handling ...
        pass
    
    def login(self, username=None, password=None):
        # ... authentication code if needed ...
        pass
    
    # ... all existing methods ...
    
    def scrape_page(self, url: str, retries=3) -> Dict:
        # ... enhanced version with retry logic ...
        pass
    
    def scrape_all_pages(self):
        # ... existing code ...
        pass
    
    def save_data(self):
        # ... new method to save data ...
        pass
    
    def close(self):
        # ... new method to close driver ...
        pass


if __name__ == "__main__":
    # ... main execution block ...
    pass
```
