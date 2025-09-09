import time
import json
import os
import signal
import sys
import random
import traceback
import socket
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import database
from database import Database

WEBSITES = [
    # websites of your choice
    "https://cse.buet.ac.bd/moodle/",
    "https://google.com",
    "https://prothomalo.com",
]

TRACES_PER_SITE = 1500
FINGERPRINTING_URL = "http://localhost:5050"
OUTPUT_PATH = "dataset.json"

# Initialize the database to save trace data reliably
database.db = Database(WEBSITES)

""" Signal handler to ensure data is saved before quitting. """


def signal_handler(sig, frame):
    print("\nReceived termination signal. Exiting gracefully...")
    try:
        database.db.export_to_json(OUTPUT_PATH)
    except:
        pass
    sys.exit(0)


signal.signal(signal.SIGINT, signal_handler)


"""
Some helper functions to make your life easier.
"""


def is_server_running(host='127.0.0.1', port=5050, debug=True):
    """Check if the Flask server is running."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex((host, port))
    sock.close()
    return result == 0


def setup_webdriver():
    """Set up the Selenium WebDriver with Chrome options."""
    chrome_options = Options()
    chrome_options.add_argument("--window-size=1920,1080")
    # chrome_options.add_argument("--headless=new")
    # chrome_options.add_argument("--disable-gpu")
    # chrome_options.add_argument("--no-sandbox")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver


def retrieve_traces_from_backend(driver):
    """Retrieve traces from the backend API."""
    traces = driver.execute_script("""
        return fetch('/api/get_results')
            .then(response => response.ok ? response.json() : {traces: []})
            .then(data => data.traces || [])
            .catch(() => []);
    """)

    count = len(traces) if traces else 0
    print(
        f"  - Retrieved {count} traces from backend API" if count else "  - No traces found in backend storage")
    return traces or []


def clear_trace_results(driver, wait):
    """Clear all results from the backend by pressing the button."""
    clear_button = driver.find_element(
        By.XPATH, "//button[contains(text(), 'Clear all results')]")
    clear_button.click()

    wait.until(EC.text_to_be_present_in_element(
        (By.XPATH, "//div[@role='alert']"), "cleared"))


def is_collection_complete():
    """Check if target number of traces have been collected."""
    current_counts = database.db.get_traces_collected()
    remaining_counts = {website: max(0, TRACES_PER_SITE - count)
                        for website, count in current_counts.items()}
    return sum(remaining_counts.values()) == 0


"""
Your implementation starts here.
"""


def collect_single_trace(driver, wait, website_url):
    """ Implement the trace collection logic here. 
    1. Open the fingerprinting website
    2. Click the button to collect trace
    3. Open the target website in a new tab
    4. Interact with the target website (scroll, click, etc.)
    5. Return to the fingerprinting tab and close the target website tab
    6. Wait for the trace to be collected
    7. Return success or failure status
    """
    try:
        # Step 1: Go to the fingerprinting page
        driver.get(FINGERPRINTING_URL)
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

        # ✅ Step 2: Click "Collect Trace Data" button
        trace_button = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(text(), 'Collect trace')]")))
        trace_button.click()

        # Step 3: Open target website in new tab
        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[1])
        driver.get(website_url)
        time.sleep(3)

        # Step 4: Interact (scroll, etc.)
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight / 2);")
        time.sleep(random.uniform(1, 2))
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(random.uniform(1, 2))

        # Step 5: Close tab, return to fingerprinting tab
        driver.close()
        driver.switch_to.window(driver.window_handles[0])

        # Step 6: Wait for traces to appear
        time.sleep(3)
        traces = retrieve_traces_from_backend(driver)

        if not traces:
            print("Trace not collected.")
            return False

        # Step 7: Save and clear
        clear_trace_results(driver, wait)
        for trace in traces:
            success = database.db.save_trace(
                website_url, random.randint(0, 100000), trace)
            if not success:
                return False
        return True
    except Exception as e:
        print(f"Error during trace collection for {website_url}: {e}")
        traceback.print_exc()
        return False


def collect_fingerprints(driver, target_counts=None):
    """ Implement the main logic to collect fingerprints.
    1. Calculate the number of traces remaining for each website
    2. Open the fingerprinting website
    3. Collect traces for each website until the target number is reached
    4. Save the traces to the database
    5. Return the total number of new traces collected
    """
    wait = WebDriverWait(driver, 10)
    trace_counts = database.db.get_traces_collected()
    total_collected = 0

    if target_counts is None:
        target_counts = {site: TRACES_PER_SITE for site in WEBSITES}

    for website in WEBSITES:
        collected = trace_counts.get(website, 0)
        remaining = max(0, target_counts[website] - collected)

        print(
            f"\nCollecting traces for {website} ({collected}/{target_counts[website]})")
        for _ in range(remaining):
            success = collect_single_trace(driver, wait, website)
            if success:
                total_collected += 1
            else:
                print("Skipped due to error.")
            # Cooldown to prevent bot detection
            time.sleep(random.uniform(2, 5))
    return total_collected


def main():
    """ Implement the main function to start the collection process.
    1. Check if the Flask server is running
    2. Initialize the database
    3. Set up the WebDriver
    4. Start the collection process, continuing until the target number of traces is reached
    5. Handle any exceptions and ensure the WebDriver is closed at the end
    6. Export the collected data to a JSON file
    7. Retry if the collection is not complete
    """
    print("Starting fingerprint collection...")

    if not is_server_running():
        print("Flask server not running at http://localhost:5050. Start it first.")
        return

    # Initialize DB and driver
    database.db.init_database()
    driver = setup_webdriver()

    try:
        while not is_collection_complete():
            newly_collected = collect_fingerprints(driver)
            print(f"\n{newly_collected} new traces collected.")
    except Exception as e:
        print(f"Unexpected error: {e}")
        traceback.print_exc()
    finally:
        print("Exporting dataset...")
        database.db.export_to_json(OUTPUT_PATH)
        driver.quit()
        print("Finished trace collection.")


if __name__ == "__main__":
    main()
