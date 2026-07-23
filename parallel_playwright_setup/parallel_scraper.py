import asyncio
from pathlib import Path
from typing import List
from playwright.async_api import async_playwright

STATE_FILE = Path(__file__).parent / "storage_state.json"

async def scrape_worker(worker_id: int, browser, url: str):
    """
    Worker task using non-persistent context with storage_state.
    Each worker gets an isolated memory context sharing the same saved state/session.
    """
    kwargs = {}
    if STATE_FILE.exists():
        kwargs["storage_state"] = str(STATE_FILE)

    # Isolated context per worker (No SingletonLock contention)
    context = await browser.new_context(**kwargs)
    page = await context.new_page()

    try:
        print(f"[Worker {worker_id}] Scraping target: {url}")
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        
        # Example interaction / extraction
        title = await page.title()
        print(f"[Worker {worker_id}] Successfully loaded: {title}")
        
    except Exception as e:
        print(f"[Worker {worker_id}] Error scraping {url}: {e}")
    finally:
        await context.close()

async def run_parallel_scraper(targets: List[str], max_workers: int = 4):
    """
    Launches a single Playwright browser instance and runs multiple worker contexts concurrently.
    """
    async with async_playwright() as p:
        print(f"Starting browser with {max_workers} parallel workers...")
        browser = await p.chromium.launch(headless=True)

        semaphore = asyncio.Semaphore(max_workers)

        async def sem_worker(worker_id: int, url: str):
            async with semaphore:
                await scrape_worker(worker_id, browser, url)

        tasks = [
            sem_worker(i % max_workers + 1, url)
            for i, url in enumerate(targets)
        ]

        await asyncio.gather(*tasks)
        await browser.close()
        print("All parallel tasks completed.")

if __name__ == "__main__":
    sample_targets = [
        "https://www.threads.net/@zuck",
        "https://www.threads.net/@mosseri",
        "https://www.threads.net/@instagram",
        "https://www.threads.net/@creators",
    ]
    # Configure replies_workers / max_workers > 1 without profile lock errors
    asyncio.run(run_parallel_scraper(sample_targets, max_workers=4))
