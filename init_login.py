import time
from playwright.sync_api import sync_playwright
from monitor.browser_config import get_browser_context

def initial_auth():
    print("🚀 Starting Playwright Core Browser...")
    with sync_playwright() as p:
        context = get_browser_context(p, headless=False)
        page = context.new_page()
        
        print("🌐 Navigating to X.com login page...")
        page.goto("https://x.com/i/flow/login")
        
        print("\n" + "="*50)
        print("👉 ACTION REQUIRED:")
        print("1. Log into your burner Twitter/X account manually in the browser window.")
        print("2. Navigate all the way to your home feed dashboard.")
        print("3. Once your feed loads completely, return here and press ENTER.")
        print("="*50 + "\n")
        
        input("Press Enter AFTER you have successfully logged in and can see your timeline... ")
        
        # Quick validation check: verify we are actually logged in by checking the URL
        print("\n🔄 Verifying and saving session...")
        page.goto("https://x.com/home")
        time.sleep(3) # Let data populate
        
        current_url = page.url
        if "home" in current_url:
            print("✅ Session verified! Cookies have been locked down inside your `.tw_profile` directory.")
        else:
            print("⚠️ Warning: It looks like you aren't on the home feed. URL found:", current_url)
            
        context.close()

if __name__ == "__main__":
    initial_auth()