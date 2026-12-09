
"""
Week 1 - Day 3 - Task 1
Capture a Live Cricket Score using Playwright

Target: Australia vs New Zealand
Supports: Headed and Headless execution
"""

# ================================================================
# STEP 1 - IMPORT REQUIRED PLAYWRIGHT TOOLS
# ================================================================

from pathlib import Path
import os

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError,
)


# ================================================================
# STEP 2 - CONFIGURATION
# ================================================================

CRICBUZZ_URL = (
    "https://www.cricbuzz.com/cricket-match/live-scores"
)

# Identify Australia vs New Zealand using team image attributes.
MATCH_CONTAINER_SELECTOR = (
    'div.flex.flex-col.gap-3.my-2'
    ':has(img[alt="australia"])'
    ':has(img[alt="new-zealand"])'
)

# Identify Australia's score element.
SCORE_SELECTOR = (
    'span.font-medium'
    '[class~="wb:font-semibold"]'
    '[class~="text-cbTxtPrim"]'
    '[class~="dark:text-cbWhite"]'
    '[class~="w-1/2"]'
    '[class~="truncate"]'
)

PROJECT_FOLDER = Path(__file__).resolve().parent

SCREENSHOT_PATH = PROJECT_FOLDER / "score.png"

DEBUG_SCREENSHOT_PATH = (
    PROJECT_FOLDER / "headless_debug.png"
)

# Default browser mode is headed.
# Set PLAYWRIGHT_HEADLESS=true for headless execution.
HEADLESS = (
    os.getenv("PLAYWRIGHT_HEADLESS", "false")
    .strip()
    .lower() == "true"
)

SCORE_WAIT_TIMEOUT_MS = 30_000


# ================================================================
# STEP 3 - MAIN FUNCTION
# ================================================================

def main() -> int:

    print("=" * 60)
    print("WEEK 1 - DAY 3 - PLAYWRIGHT: AUSTRALIA vs NEW ZEALAND")
    print("=" * 60)

    print(
        f"\nBrowser mode: "
        f"{'HEADLESS' if HEADLESS else 'HEADED'}"
    )

    print(f"Opening: {CRICBUZZ_URL}")

    browser = None
    page = None

    # Track the current execution step for diagnostics.
    current_step = "Browser initialization"

    # Start Playwright and release its runtime on exit.
    with sync_playwright() as playwright:

        try:

            # ====================================================
            # STEP 4 - LAUNCH CHROMIUM
            # ====================================================

            current_step = "Chromium launch"

            browser = playwright.chromium.launch(
                headless=HEADLESS
            )

            print("\nChromium launched successfully.")

            # ====================================================
            # STEP 5 - CREATE A NEW BROWSER PAGE
            # ====================================================

            current_step = "Browser page creation"

            page = browser.new_page(
                viewport={
                    "width": 1440,
                    "height": 1000
                }
            )

            # ====================================================
            # STEP 6 - OPEN CRICBUZZ LIVE-SCORES PAGE
            # ====================================================

            current_step = "Page navigation"

            page.goto(
                CRICBUZZ_URL,
                wait_until="domcontentloaded",
                timeout=60_000,
            )

            print("\nCricbuzz page loaded successfully.")

            # ====================================================
            # STEP 7 - IDENTIFY THE MATCH CONTAINER
            # ====================================================

            current_step = "Match identification"

            match_locator = page.locator(
                MATCH_CONTAINER_SELECTOR
            )

            match_locator.wait_for(
                state="visible",
                timeout=SCORE_WAIT_TIMEOUT_MS,
            )

            print(
                "Australia vs New Zealand match identified."
            )

            # ====================================================
            # STEP 8 - LOCATE AUSTRALIA'S SCORE
            # ====================================================

            current_step = "Score element identification"

            score_locator = match_locator.locator(
                SCORE_SELECTOR
            )

            score_count = score_locator.count()

            print(
                f"Matching score elements: {score_count}"
            )

            if score_count != 1:
                raise ValueError(
                    "Expected exactly one Australia score element. "
                    f"Found: {score_count}"
                )

            # ====================================================
            # STEP 9 - WAIT FOR SCORE VISIBILITY
            # ====================================================

            current_step = "Score visibility"

            score_locator.wait_for(
                state="visible",
                timeout=SCORE_WAIT_TIMEOUT_MS,
            )

            # ====================================================
            # STEP 10 - EXTRACT CURRENT SCORE
            # ====================================================

            current_step = "Score extraction"

            score_text = score_locator.inner_text().strip()

            if not score_text:
                raise ValueError(
                    "Australia score element is empty."
                )

            # ====================================================
            # STEP 11 - PRINT SCORE IN TERMINAL
            # ====================================================

            current_step = "Terminal output"

            print(
                "\nAustralia vs New Zealand score captured:"
            )

            print("-" * 60)
            print(score_text)
            print("-" * 60)

            # ====================================================
            # STEP 12 - SAVE SCREENSHOT
            # ====================================================

            current_step = "Screenshot capture"

            page.screenshot(
                path=str(SCREENSHOT_PATH),
                full_page=True,
            )

            print(
                f"\nScreenshot saved: {SCREENSHOT_PATH}"
            )

            print("\nCapture completed successfully.")

            return 0

        # ========================================================
        # STEP 13 - HANDLE PLAYWRIGHT TIMEOUT
        # ========================================================

        except PlaywrightTimeoutError:

            print(
                f"\nTimeout occurred during: {current_step}"
            )

            # Collect diagnostic information.
            if page is not None:

                try:

                    print("\n--- DEBUG INFORMATION ---")

                    print(f"Current URL: {page.url}")

                    print(
                        f"Page title: {page.title()}"
                    )

                    australia_count = page.locator(
                        'img[alt="australia"]'
                    ).count()

                    new_zealand_count = page.locator(
                        'img[alt="new-zealand"]'
                    ).count()

                    match_count = page.locator(
                        MATCH_CONTAINER_SELECTOR
                    ).count()

                    print(
                        f"Australia image count: "
                        f"{australia_count}"
                    )

                    print(
                        f"New Zealand image count: "
                        f"{new_zealand_count}"
                    )

                    print(
                        f"Match container count: "
                        f"{match_count}"
                    )

                    # Capture the page for investigation.
                    page.screenshot(
                        path=str(DEBUG_SCREENSHOT_PATH),
                        full_page=True,
                    )

                    print(
                        f"\nDebug screenshot saved: "
                        f"{DEBUG_SCREENSHOT_PATH}"
                    )

                except Exception as debug_error:

                    print(
                        f"Could not collect diagnostics: "
                        f"{debug_error}"
                    )

            print("\nPossible reasons:")
            print("1. Match information was not rendered.")
            print("2. Cricbuzz changed its HTML structure.")
            print("3. Headless execution received different content.")
            print("4. The required element exceeded the timeout.")

            return 1

        # ========================================================
        # STEP 14 - HANDLE VALIDATION ERRORS
        # ========================================================

        except ValueError as error:

            print(f"\nValidation error: {error}")
            return 1

        # ========================================================
        # STEP 15 - HANDLE UNEXPECTED ERRORS
        # ========================================================

        except Exception as error:

            print(
                f"\nUnexpected error during {current_step}: "
                f"{error}"
            )

            return 1

        # ========================================================
        # STEP 16 - CLEANUP
        # ========================================================

        finally:

            if browser is not None:

                browser.close()

                print("\nChromium browser closed.")


# ================================================================
# STEP 17 - PROGRAM ENTRY POINT
# ================================================================

if __name__ == "__main__":

    raise SystemExit(main())
