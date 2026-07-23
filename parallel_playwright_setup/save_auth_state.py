import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

OUTPUT_STATE = Path(__file__).parent / "storage_state.json"

async def save_session():
    """
    One-time setup script to log in or prepare session state,
    and save cookies / local storage to storage_state.json.
    """
    async with async_playwright() as p:
        print("Launching browser for initial authentication/session setup...")
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print("Navigating to https://www.threads.net ...")
        await page.goto("https://www.threads.net")

        print("\n" + "="*60)
        print("ACTION REQUIRED:")
        print("1. Log in or complete any required page verification in the browser window.")
        print("2. Once ready, press ENTER in this terminal to save session state.")
        print("="*60 + "\n")
        
        input("Press ENTER after completing login/session setup: ")

        # Save cookies and local storage state into storage_state.json
        await context.storage_state(path=str(OUTPUT_STATE))
        print(f"✅ Storage state successfully saved to: {OUTPUT_STATE.resolve()}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(save_session())
