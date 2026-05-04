"""
automation.py - Playwright Browser Automation
===============================================
Contains the core automation logic:
- Launching the browser
- Navigating to the transliteration website
- Entering Singlish text
- Clicking the transliterate button
- Capturing the Sinhala output
- Handling retries and waits
"""

import time
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from config import (
    URL,
    INPUT_SELECTOR,
    TRANSLITERATE_BUTTON_SELECTOR,
    OUTPUT_SELECTOR,
    PAGE_LOAD_TIMEOUT,
    TYPING_DELAY,
    POST_CLICK_WAIT,
    OUTPUT_WAIT_TIMEOUT,
    BETWEEN_TESTS_DELAY,
    MAX_RETRIES,
    RETRY_DELAY,
    HEADLESS,
    SLOW_MO,
)


class TransliterationAutomation:
    """
    Manages the browser lifecycle and transliteration workflow.

    Usage
    -----
    with TransliterationAutomation() as bot:
        result = bot.transliterate("ayubowan")
        print(result)  # Sinhala output text
    """

    def __init__(self):
        """Initialize Playwright objects (set to None until start)."""
        self.playwright = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None

    # -- Context Manager Support --

    def __enter__(self):
        """Start the browser when entering the context."""
        self.start_browser()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Close the browser when exiting the context."""
        self.close_browser()

    # -- Browser Lifecycle --

    def start_browser(self) -> None:
        """
        Launch the Chromium browser and navigate to the target URL.
        Waits until the page is fully loaded.
        """
        print("[INFO] Launching browser...")
        self.playwright = sync_playwright().start()

        # Launch Chromium (set headless=True to run without GUI)
        self.browser = self.playwright.chromium.launch(
            headless=HEADLESS,
            slow_mo=SLOW_MO,
        )

        # Create a new browser context and page
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

        # Navigate to the transliteration website
        print(f"[INFO] Navigating to {URL}")
        self.page.goto(URL, wait_until="networkidle", timeout=PAGE_LOAD_TIMEOUT)

        # Give the page extra time to render dynamic content
        self.page.wait_for_timeout(2000)
        print("[OK] Page loaded successfully!\n")

    def close_browser(self) -> None:
        """Safely close all browser resources."""
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        print("\n[INFO] Browser closed.")

    # -- Core Transliteration Logic --

    def transliterate(self, singlish_text: str) -> str:
        """
        Enter the Singlish text, click Transliterate, and return the Sinhala output.

        Parameters
        ----------
        singlish_text : str
            The Singlish (romanized Sinhala) text to transliterate.

        Returns
        -------
        str
            The Sinhala text output from the website.
            Returns an empty string if output could not be captured.
        """
        if not self.page:
            raise RuntimeError("Browser is not started. Call start_browser() first.")

        # Step 1: Clear the input field
        self._clear_input()

        # Step 2: Type the Singlish text with simulated human typing speed
        self._type_input(singlish_text)

        # Step 3: Click the Transliterate button
        self._click_transliterate()

        # Step 4: Wait and capture the output with retry logic
        output = self._capture_output_with_retry()

        # Step 5: Pause before next test case
        self.page.wait_for_timeout(BETWEEN_TESTS_DELAY)

        return output

    # -- Private Helper Methods --

    def _clear_input(self) -> None:
        """Clear the input textarea before typing new text."""
        try:
            input_field = self.page.locator(INPUT_SELECTOR).first
            input_field.wait_for(state="visible", timeout=5000)

            # Triple-click to select all text, then delete
            input_field.click(click_count=3)
            self.page.keyboard.press("Backspace")

            # Also try using fill("") as a fallback to ensure it's empty
            input_field.fill("")
            self.page.wait_for_timeout(500)
        except Exception as e:
            print(f"   [WARN] Could not clear input field - {e}")

    def _type_input(self, text: str) -> None:
        """
        Type text into the input textarea with a simulated typing delay.

        Parameters
        ----------
        text : str
            The Singlish text to type.
        """
        try:
            input_field = self.page.locator(INPUT_SELECTOR).first
            input_field.wait_for(state="visible", timeout=5000)

            # Click to focus the input field
            input_field.click()

            # Type character by character with delay (simulates human typing)
            input_field.type(text, delay=TYPING_DELAY)
            self.page.wait_for_timeout(500)
        except Exception as e:
            print(f"   [ERROR] Error typing input: {e}")
            raise

    def _click_transliterate(self) -> None:
        """Click the Transliterate button and wait for processing."""
        try:
            button = self.page.locator(TRANSLITERATE_BUTTON_SELECTOR).first
            button.wait_for(state="visible", timeout=5000)
            button.click()

            # Wait for the transliteration to process
            self.page.wait_for_timeout(POST_CLICK_WAIT)
        except Exception as e:
            print(f"   [ERROR] Error clicking transliterate button: {e}")
            raise

    def _capture_output_with_retry(self) -> str:
        """
        Attempt to capture the output text with retry logic.
        Retries up to MAX_RETRIES times if the output is empty.

        Returns
        -------
        str
            The captured Sinhala text, or empty string if all retries fail.
        """
        for attempt in range(1, MAX_RETRIES + 1):
            output = self._read_output()

            if output:  # Non-empty output found
                return output

            # Output was empty -- retry after a delay
            if attempt < MAX_RETRIES:
                print(f"   [RETRY] Output empty, retrying ({attempt}/{MAX_RETRIES})...")
                self.page.wait_for_timeout(RETRY_DELAY)

        # All retries exhausted
        print("   [WARN] Could not capture output after all retries.")
        return ""

    def _read_output(self) -> str:
        """
        Read the text content from the output element.

        Returns
        -------
        str
            The text from the output textarea/element.
        """
        try:
            output_element = self.page.locator(OUTPUT_SELECTOR).first
            output_element.wait_for(state="visible", timeout=OUTPUT_WAIT_TIMEOUT)

            # Try input_value() first (works for <textarea> and <input>)
            output_text = output_element.input_value()

            # Fallback to inner_text() if input_value() returns empty
            # (works for <div>, <span>, <p> elements)
            if not output_text:
                output_text = output_element.inner_text()

            return output_text.strip()

        except Exception as e:
            print(f"   [WARN] Could not read output - {e}")
            return ""
