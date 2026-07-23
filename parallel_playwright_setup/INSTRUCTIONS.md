# Resolving Parallel Playwright Profile Lock Error

## Problem Overview
When using `launch_persistent_context` with a fixed `user_data_dir`, Playwright locks the profile directory using Chromium's `SingletonLock`. 

If multiple workers attempt to run in parallel using the same persistent directory, Playwright/Chromium throws or handles:
> `Persistent Playwright profile cannot be used in parallel. Forcing replies_workers=1`

## Solution: Storage State + Isolated Contexts
Instead of sharing a persistent directory on disk, save the authentication/cookies once to `storage_state.json`, and pass that state into isolated browser contexts (`browser.new_context(storage_state=...)`) for each parallel worker.

---

## Step-by-Step Instructions

### Step 1: Save Session State (One-time Setup)
Run the `save_auth_state.py` script to open a browser window and save your cookies/local storage:

```bash
python parallel_playwright_setup/save_auth_state.py
```
1. Log into your account or navigate the page if required.
2. Return to the terminal and press **ENTER**.
3. A `storage_state.json` file will be created in `parallel_playwright_setup/`.

---

### Step 2: Run Parallel Scraper with Multiple Workers
Run `parallel_scraper.py` to execute tasks concurrently across multiple workers (`max_workers > 1` / `replies_workers > 1`):

```bash
python parallel_playwright_setup/parallel_scraper.py
```

---

### Summary of Changes in Code
- **Old (Persistent Context - Profile Locked):**
  ```python
  # Locked profile on disk -> Forces worker count to 1
  context = await playwright.chromium.launch_persistent_context(user_data_dir="./user_data")
  ```

- **New (Shared Browser + Storage State - Fully Parallel):**
  ```python
  browser = await playwright.chromium.launch(headless=True)
  # Spawns independent memory contexts sharing session state
  context = await browser.new_context(storage_state="storage_state.json")
  ```
