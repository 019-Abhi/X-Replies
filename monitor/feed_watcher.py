import time
import yaml
from playwright.sync_api import sync_playwright
from monitor.browser_config import get_browser_context

# Load your filter rules (keywords, min_likes) directly from the central config
with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

KEYWORDS = config["twitter"]["keywords"]
MIN_LIKES = config["twitter"]["min_likes"]

def parse_engagement_count(text_val):
    """Converts metric formats like '1.2K' or '4M' into real filterable integers."""
    if not text_val:
        return 0
    text_val = text_val.upper().strip()
    try:
        if 'K' in text_val:
            return int(float(text_val.replace('K', '')) * 1000)
        if 'M' in text_val:
            return int(float(text_val.replace('M', '')) * 1000000)
        return int(text_val) if text_val.isdigit() else 0
    except ValueError:
        return 0

def scan_home_timeline(headless=True):
    """
    Launches your saved browser profile context, scans the active timeline elements,
    and returns a clean payload of viral matches.
    """
    matched_tweets = []
    
    with sync_playwright() as p:
        # Pulls your persistent session profile (.tw_profile) automatically
        context = get_browser_context(p, headless=headless)
        page = context.new_page()
        
        print("🌐 Opening home timeline...")
        page.goto("https://x.com/home")
        
        try:
            # Wait up to 15 seconds for the core timeline cards to populate the DOM
            page.wait_for_selector('article[data-testid="tweet"]', timeout=15000)
        except Exception:
            print("⚠️ Timeline timeline elements didn't render. Is the login session expired?")
            context.close()
            return []

        # Pull down a small scroll step to wake up lazy-loading images and data blocks
        page.mouse.wheel(0, 800)
        time.sleep(2)

        # Scrape all rendered tweet containers currently visible on screen
        tweet_elements = page.query_selector_all('article[data-testid="tweet"]')
        print(f"📊 Scanned {len(tweet_elements)} raw timeline cards. Filtering items...")

        for el in tweet_elements:
            # 1. Pull the tweet text block safely
            text_node = el.query_selector('div[data-testid="tweetText"]')
            if not text_node:
                continue
            tweet_text = text_node.inner_text()

            # 2. Key Match Filter check
            has_keyword = any(kw.lower() in tweet_text.lower() for kw in KEYWORDS)
            if not has_keyword:
                continue

            # 3. Pull the like count metric safely
            like_node = el.query_selector('div[data-testid="like"]')
            like_text = like_node.inner_text() if like_node else "0"
            like_count = parse_engagement_count(like_text)

            # 4. Engagement check
            if like_count >= MIN_LIKES:
                # 5. Extract the explicit status link
                link_node = el.query_selector('a[href*="/status/"]')
                tweet_url = f"https://x.com{link_node.get_attribute('href')}" if link_node else "https://x.com"

                # Strip out query tracking strings (like ?s=46) to keep URL clean
                if "?" in tweet_url:
                    tweet_url = tweet_url.split("?")[0]

                matched_tweets.append({
                    "text": tweet_text,
                    "url": tweet_url,
                    "likes": like_count
                })

        context.close()
    
    return matched_tweets

if __name__ == "__main__":
    print("📡 Executing quick dry-run scan on visible timeline...")
    results = scan_home_timeline(headless=False)
    print(f"\n✅ Scan finished. Found {len(results)} matches matching criteria.")
    for r in results:
        print(f"-> [{r['likes']} likes] {r['url']}\n   Text: {r['text'][:80]}...\n")