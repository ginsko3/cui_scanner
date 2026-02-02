import time
from googlesearch import search
from logger import setup_logger
import config

logger = setup_logger()

def perform_dork_scan(domain, num_results=10, progress_callback=None):
    """
    Performs Google Dork searches for CUI patterns on a specific domain.
    Returns a list of found URLs with metadata.
    """
    found_items = []
    
    # Load patterns dynamically
    patterns = config.load_patterns()
    
    # Define dork queries
    queries = [f'site:{domain} "{p}"' for p in patterns]
    total_queries = len(queries)

    logger.info(f"Starting Google Dork scan for domain: {domain}")

    for i, query in enumerate(queries):
        try:
            logger.info(f"Executing dork: {query}")
            
            if progress_callback:
                progress = int(((i) / total_queries) * 100)
                progress_callback(progress, f"Executing dork {i+1}/{total_queries}: {query}")

            # Pause to be polite to Google
            time.sleep(2) 
            
            results = search(query, num_results=num_results, advanced=True)
            
            for result in results:
                item = {
                    "url": result.url,
                    "pattern": f"Dork: {query}",
                    "match": result.title if hasattr(result, 'title') else "Google Result",
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                found_items.append(item)
                logger.warning(f"Dork found candidate: {result.url}")

        except Exception as e:
            logger.error(f"Error executing dork '{query}': {e}")
            
    if progress_callback:
        progress_callback(100, "Dork scan complete")

    return found_items
