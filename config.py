"""
config.py - Configuration Constants
====================================
Contains all configurable values for the Playwright automation system.
Centralizing these makes it easy to update selectors, timeouts, and URLs
without modifying the core logic.
"""

# ─────────────────────────────────────────────
# Target Website
# ─────────────────────────────────────────────
URL = "https://www.pixelssuite.com/chat-translator"

# ─────────────────────────────────────────────
# CSS / Playwright Selectors
# ─────────────────────────────────────────────
# NOTE: If these selectors do not match the live website,
# inspect the page in DevTools and update them here.

# The textarea where Singlish text is entered
INPUT_SELECTOR = "textarea#singlish-input, textarea[placeholder*='Singlish'], textarea:first-of-type"

# The button that triggers transliteration
TRANSLITERATE_BUTTON_SELECTOR = "button:has-text('Transliterate'), button:has-text('transliterate'), button.translate-btn"

# The textarea / element where Sinhala output appears
OUTPUT_SELECTOR = "textarea#sinhala-output, textarea[placeholder*='Sinhala'], div.output-text, textarea:nth-of-type(2)"

# ─────────────────────────────────────────────
# Timing & Delays (in milliseconds)
# ─────────────────────────────────────────────

# Time to wait for the page to fully load after navigation
PAGE_LOAD_TIMEOUT = 15000  # 15 seconds

# Delay between each keystroke (simulates human typing)
TYPING_DELAY = 50  # 50 ms per character

# Time to wait after clicking the transliterate button
# before attempting to read the output
POST_CLICK_WAIT = 3000  # 3 seconds

# Maximum time to wait for the output to appear
OUTPUT_WAIT_TIMEOUT = 10000  # 10 seconds

# Delay between processing consecutive test cases
BETWEEN_TESTS_DELAY = 2000  # 2 seconds

# Maximum number of retries when output is not available
MAX_RETRIES = 3

# Delay between retries (in milliseconds)
RETRY_DELAY = 2000  # 2 seconds

# ─────────────────────────────────────────────
# Excel Column Mapping (1-indexed for openpyxl)
# ─────────────────────────────────────────────
COL_TC_ID = 1           # Column A - Test Case ID
COL_INPUT_LENGTH = 2    # Column B - Input Length Type (S/M/L)
COL_INPUT = 3           # Column C - Input (Singlish text)
COL_EXPECTED = 4        # Column D - Expected Output (Sinhala text)
COL_ACTUAL = 5          # Column E - Actual Output (filled by automation)
COL_STATUS = 6          # Column F - Status (PASS/FAIL)
COL_INPUT_TYPES = 7     # Column G - Singlish input types covered
COL_EVIDENCE = 8        # Column H - Evidence or rationale for input type

# The row where test data starts (row 1 = header)
DATA_START_ROW = 2

# ─────────────────────────────────────────────
# Browser Settings
# ─────────────────────────────────────────────
HEADLESS = False  # Set to True to run browser in background (no UI)
SLOW_MO = 100     # Slow down Playwright operations by this many ms (for visibility)
