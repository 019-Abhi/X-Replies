import os
from playwright.sync_api import sync_playwright

PROFILE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".tw_profile")

def get_browser_context(p, headless=False):
    """
    Launches an advanced, obfuscated persistent Chromium instance.
    Removes default automation flags to allow seamless manual login.
    """
    if not os.path.exists(PROFILE_DIR):
        os.makedirs(PROFILE_DIR)

    context = p.chromium.launch_persistent_context(
        user_data_dir=PROFILE_DIR,
        headless=headless,
        viewport={"width": 1280, "height": 720},
        user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        # High-level bypass arguments: removes the 'controlled by automation' banners
        args=[
            "--disable-blink-features=AutomationControlled",
            "--start-maximized"
        ]
    )
    
    # Advanced injection: Evaluates on every page load to hide the webdriver property completely
    context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    context.set_default_timeout(30000)
    return context