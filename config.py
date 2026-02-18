# Configuration settings for the scraper

BASE_URL = "https://www.nrsc.gov.in"
START_URL = "https://www.nrsc.gov.in/nrscnew/index.php"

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
MAX_PAGES = None

# Delay between requests (seconds)
REQUEST_DELAY = 2

# Output file
OUTPUT_FILE = "output/scraped_data.json"