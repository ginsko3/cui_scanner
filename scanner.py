import argparse
import requests
from bs4 import BeautifulSoup
import re
import json
import time
from urllib.parse import urljoin, urlparse
import config
from logger import setup_logger
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = setup_logger()

class CUIScanner:
    def __init__(self, start_url, depth=1, output_file="cui_report.json", rate_limit=0.5, progress_callback=None):
        self.start_url = start_url
        self.depth = depth
        self.output_file = output_file
        self.visited = set()
        self.found_items = []
        self.rate_limit = rate_limit
        self.progress_callback = progress_callback
        
        # Load and compile patterns dynamically
        raw_patterns = config.load_patterns()
        self.patterns = [re.compile(p, re.IGNORECASE) for p in raw_patterns]

    def is_valid_url(self, url):
        parsed = urlparse(url)
        return bool(parsed.netloc) and bool(parsed.scheme)

    def scan_text(self, text, url):
        """Scans text for CUI patterns."""
        for pattern in self.patterns:
            matches = pattern.findall(text)
            if matches:
                for match in matches:
                    logger.warning(f"Found CUI candidate: '{match}' at {url}")
                    self.found_items.append({
                        "url": url,
                        "pattern": pattern.pattern,
                        "match": match,
                        "timestamp": time.strftime(config.DATE_FORMAT)
                    })

    @retry(
        retry=retry_if_exception_type((requests.RequestException, ConnectionError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def fetch_url(self, url):
        """Fetch URL with retry logic."""
        time.sleep(self.rate_limit)  # Rate limiting
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response

    def crawl(self, url, current_depth):
        if current_depth > self.depth:
            return
        
        if url in self.visited:
            return

        logger.info(f"Scanning: {url} (Depth: {current_depth})")
        if self.progress_callback:
            self.progress_callback(len(self.visited), f"Scanning {url} (Depth: {current_depth})")
            
        self.visited.add(url)

        try:
            response = self.fetch_url(url)
            
            # Basic content type check
            if 'text/html' not in response.headers.get('Content-Type', ''):
                logger.info(f"Skipping non-HTML content: {url}")
                return

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Scan visible text
            text = soup.get_text(separator=' ', strip=True)
            self.scan_text(text, url)

            # Find links for next depth
            if current_depth < self.depth:
                for link in soup.find_all('a', href=True):
                    next_url = urljoin(url, link['href'])
                    if self.is_valid_url(next_url):
                        # Optional: Restrict to same domain to avoid crawling the whole internet
                        if urlparse(next_url).netloc == urlparse(self.start_url).netloc:
                            self.crawl(next_url, current_depth + 1)

        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url} after retries: {e}")

    def run(self):
        logger.info(f"Starting scan on {self.start_url} with depth {self.depth}")
        self.crawl(self.start_url, 0)
        
        logger.info(f"Scan complete. Found {len(self.found_items)} items.")
        
        with open(self.output_file, 'w') as f:
            json.dump(self.found_items, f, indent=4)
        
        logger.info(f"Report saved to {self.output_file}")

def crawl_and_scan(url, depth=1, progress_callback=None):
    """Wrapper function for app.py to call."""
    # We don't need output_file here as app.py handles saving, but CUIScanner expects it.
    # We can pass a dummy one or update CUIScanner to make it optional.
    # For now, let's just pass a dummy one, we will return the found items anyway.
    scanner = CUIScanner(url, depth=depth, output_file="dummy.json", progress_callback=progress_callback)
    scanner.crawl(url, 0)
    return scanner.found_items

def main():
    parser = argparse.ArgumentParser(description="CUI Web Scanner")
    parser.add_argument("--url", required=True, help="Target URL to scan")
    parser.add_argument("--depth", type=int, default=1, help="Crawl depth (default: 1)")
    parser.add_argument("--output", default="cui_report.json", help="Output JSON report file")
    
    args = parser.parse_args()
    
    scanner = CUIScanner(args.url, args.depth, args.output)
    scanner.run()

if __name__ == "__main__":
    main()
