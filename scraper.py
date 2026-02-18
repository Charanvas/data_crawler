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
        self.driver = None
        self.visited_urls: Set[str] = set()
        self.scraped_data: List[Dict] = []
        self.setup_driver()
        
    def setup_driver(self):
        """Initialize Selenium WebDriver"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')  # Run in background
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        # Initialize WebDriver Change this to your chromedriver path
        service = Service("/opt/homebrew/bin/chromedriver")
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        print("✓ WebDriver initialized successfully")
    
    def is_valid_url(self, url: str) -> bool:
        """Check if URL belongs to NRSC domain"""
        parsed = urlparse(url)
        base_parsed = urlparse(BASE_URL)
        return parsed.netloc == base_parsed.netloc
    
    def normalize_url(self, url: str) -> str:
        """Normalize URL to avoid duplicates"""
        parsed = urlparse(url)
        # Remove fragment and trailing slash
        normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized
    
    def get_page_links(self, soup: BeautifulSoup, current_url: str) -> Set[str]:
        """Extract all valid links from the page"""
        links = set()
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Create absolute URL
            absolute_url = urljoin(current_url, href)
            normalized_url = self.normalize_url(absolute_url)
            
            # Filter valid URLs
            if (self.is_valid_url(normalized_url) and 
                normalized_url not in self.visited_urls and
                not normalized_url.endswith(('.pdf', '.doc', '.docx', '.xls', '.xlsx', '.zip', '.rar'))):
                links.add(normalized_url)
        
        return links
    
    def remove_ignored_elements(self, soup: BeautifulSoup):
        """Remove navigation, sidebars, and other ignored elements"""
        for selector in IGNORE_SELECTORS:
            for element in soup.select(selector):
                element.decompose()
        
        # Remove comments
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()
        
        # Remove script and style tags
        for tag in soup(['script', 'style', 'noscript', 'iframe']):
            tag.decompose()
    
    def extract_headings(self, soup: BeautifulSoup) -> Dict[str, List[str]]:
        """Extract all headings"""
        headings = {
            'h1': [],
            'h2': [],
            'h3': [],
            'h4': [],
            'h5': [],
            'h6': []
        }
        
        for level in ['h1', 'h2', 'h3']:
            for heading in soup.find_all(level):
                text = heading.get_text(strip=True)
                if text:
                    headings[level].append(text)
        
        return headings
    
    def extract_paragraphs(self, soup: BeautifulSoup) -> List[str]:
        """Extract all paragraph text"""
        paragraphs = []
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text and len(text) > 10:  # Filter out very short paragraphs
                paragraphs.append(text)
        return paragraphs
    
    def extract_lists(self, soup: BeautifulSoup) -> Dict[str, List[Dict]]:
        """Extract ordered and unordered lists"""
        lists_data = {
            'ordered_lists': [],
            'unordered_lists': []
        }
        
        # Extract unordered lists
        for ul in soup.find_all('ul'):
            items = [li.get_text(strip=True) for li in ul.find_all('li', recursive=False)]
            if items:
                lists_data['unordered_lists'].append({
                    'items': items
                })
        
        # Extract ordered lists
        for ol in soup.find_all('ol'):
            items = [li.get_text(strip=True) for li in ol.find_all('li', recursive=False)]
            if items:
                lists_data['ordered_lists'].append({
                    'items': items
                })
        
        return lists_data
    
    def extract_tables(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract tables with meaningful content"""
        tables_data = []
        
        for table in soup.find_all('table'):
            table_dict = {
                'headers': [],
                'rows': []
            }
            
            # Extract headers
            headers = table.find_all('th')
            if headers:
                table_dict['headers'] = [th.get_text(strip=True) for th in headers]
            
            # Extract rows
            for tr in table.find_all('tr'):
                cells = tr.find_all(['td', 'th'])
                if cells:
                    row_data = [cell.get_text(strip=True) for cell in cells]
                    # Only add non-empty rows
                    if any(row_data):
                        table_dict['rows'].append(row_data)
            
            # Only add tables with content
            if table_dict['headers'] or table_dict['rows']:
                tables_data.append(table_dict)
        
        return tables_data
    
    def scrape_page(self, url: str) -> Dict:
        """Scrape a single page and extract all required content"""
        print(f"Scraping: {url}")
        
        try:
            # Load page with Selenium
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
            print(f"Error scraping {url}: {str(e)}")
            return None, set()
    
    def scrape_all_pages(self):
        """Scrape all pages starting from the start URL"""
        urls_to_visit = {START_URL}
        page_count = 0
        
        while urls_to_visit:
            if MAX_PAGES and page_count >= MAX_PAGES:
                print(f"Reached maximum page limit: {MAX_PAGES}")
                break
            
            url = urls_to_visit.pop()
            
            if url in self.visited_urls:
                continue
            
            self.visited_urls.add(url)
            page_count += 1
            
            print(f"\n[{page_count}] Processing: {url}")
            
            page_data, new_links = self.scrape_page(url)
            
            if page_data:
                self.scraped_data.append(page_data)
                print(f"  ✓ Extracted: {len(page_data['paragraphs'])} paragraphs, "
                      f"{len(page_data['tables'])} tables, "
                      f"{sum(len(v) for v in page_data['headings'].values())} headings")
            
            # Add new links to visit
            urls_to_visit.update(new_links - self.visited_urls)
            print(f"  Found {len(new_links)} new links | Queue: {len(urls_to_visit)} | Visited: {len(self.visited_urls)}")
        
        print(f"\n✓ Scraping completed! Total pages scraped: {page_count}")
    
    def save_to_json(self):
        """Save scraped data to JSON file"""
        # Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
        
        output_data = {
            'metadata': {
                'total_pages': len(self.scraped_data),
                'base_url': BASE_URL,
                'scrape_date': time.strftime('%Y-%m-%d %H:%M:%S')
            },
            'pages': self.scraped_data
        }
        
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Data saved to: {OUTPUT_FILE}")
        print(f"  Total pages: {len(self.scraped_data)}")
        print(f"  File size: {os.path.getsize(OUTPUT_FILE) / 1024:.2f} KB")
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            print("✓ WebDriver closed")
    
    def run(self):
        """Main execution method"""
        try:
            print("="*60)
            print("NRSC Website Scraper")
            print("="*60)
            print(f"Start URL: {START_URL}")
            print(f"Output: {OUTPUT_FILE}")
            print("="*60 + "\n")
            
            self.scrape_all_pages()
            self.save_to_json()
            
            print("\n" + "="*60)
            print("Scraping Summary")
            print("="*60)
            print(f"Pages scraped: {len(self.scraped_data)}")
            print(f"URLs visited: {len(self.visited_urls)}")
            
            # Calculate statistics
            total_paragraphs = sum(len(page['paragraphs']) for page in self.scraped_data)
            total_tables = sum(len(page['tables']) for page in self.scraped_data)
            total_headings = sum(sum(len(v) for v in page['headings'].values()) for page in self.scraped_data)
            
            print(f"Total paragraphs: {total_paragraphs}")
            print(f"Total tables: {total_tables}")
            print(f"Total headings: {total_headings}")
            print("="*60)
            
        except KeyboardInterrupt:
            print("\n\nScraping interrupted by user")
        except Exception as e:
            print(f"\n\nError during scraping: {str(e)}")
        finally:
            self.close()


if __name__ == "__main__":
    scraper = NRSCScraper()
    scraper.run()