"""
keep_awake.py - opens your Streamlit app in a real (headless) browser.

A plain HTTP ping does NOT work: Streamlit Community Cloud only counts a visitor when the
page opens its WebSocket connection, which needs a real browser. If the app is asleep this
script also clicks the "Yes, get this app back up!" button.
"""
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "").strip()
if not URL:
    print("APP_URL is not set. Add it under Settings -> Secrets and variables -> Actions -> Variables.")
    sys.exit(1)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=90000)
    time.sleep(10)

    wake = page.get_by_role("button", name=re.compile(r"get this app back up", re.I))
    if wake.count() > 0:
        print("App was asleep - clicking the wake-up button")
        wake.first.click()
        time.sleep(75)                     # give the app time to boot
    else:
        print("No wake-up button - the app was already awake")

    time.sleep(30)                         # stay connected so it counts as a real visit
    content = page.content().lower()
    browser.close()

if "gone to sleep" in content or "get this app back up" in content:
    print("The app still looks asleep.")
    sys.exit(1)
print("Done - the app is awake.")
