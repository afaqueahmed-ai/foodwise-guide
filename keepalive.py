"""Open the deployed Streamlit app in a real browser so it counts as a visit.

Streamlit Community Cloud puts apps to sleep after about 12 hours without
visitors. A plain HTTP request does not count; a real browser session does.
If the app is already asleep, this script clicks the wake-up button.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import TimeoutError as PWTimeout
from playwright.sync_api import sync_playwright

WAKE_BUTTON = "Yes, get this app back up!"
APP_MARKER = ".hero"  # element rendered by app.py when the app is running


def app_url() -> str:
    url = os.environ.get("APP_URL", "").strip()
    if not url and Path("APP_URL").exists():
        url = Path("APP_URL").read_text().strip()
    if not url.startswith("http"):
        sys.exit("APP_URL is not set. Put the app address in the APP_URL file.")
    return url


def main() -> int:
    url = app_url()
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=90_000)
        try:
            button = page.get_by_text(WAKE_BUTTON)
            button.wait_for(timeout=15_000)
            print("App was asleep. Clicking the wake-up button.")
            button.click()
        except PWTimeout:
            print("No wake-up button shown.")
        # The app renders inside an iframe on Community Cloud.
        frame = page.frame_locator("iframe").first
        try:
            frame.locator(APP_MARKER).wait_for(timeout=120_000)
            print("App is awake and rendered.")
            code = 0
        except PWTimeout:
            print("App did not render in time.")
            code = 1
        browser.close()
        return code


if __name__ == "__main__":
    sys.exit(main())
