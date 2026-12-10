import os
import pathlib
import pytest
import pytest_asyncio
from playwright.async_api import async_playwright
from config.config import Config
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.admin_page import AdminPage

HEADLESS = os.getenv("HEADLESS", str(getattr(Config, "HEADLESS", False))).lower() == "true"

BROWSER_CONFIGS = {
    "chrome": {"type": "chromium","kwargs": {"headless": HEADLESS,"args": ["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"],},},
    "edge": {"type": "chromium","kwargs": {"channel": "msedge","headless": HEADLESS,"slow_mo": 0 if HEADLESS else 300,"args": ["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"],},},
    "firefox": {"type": "firefox", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 300}},
    "webkit": {"type": "webkit", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 300}},}

@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def page():
    requested = os.getenv("BROWSER", getattr(Config, "BROWSER", "chrome")).lower()
    candidates = [requested, "chrome"] if requested != "chrome" else ["chrome"]
    async with async_playwright() as p:
        browser = None
        for name in candidates:
            if cfg := BROWSER_CONFIGS.get(name):
                try:
                    browser = await getattr(p, cfg["type"]).launch(**cfg["kwargs"])
                    break
                except Exception:
                    continue
        if not browser:browser = None
        last_err = None
        for name in candidates:
            if cfg := BROWSER_CONFIGS.get(name):
                try:
                    browser = await getattr(p, cfg["type"]).launch(**cfg["kwargs"])
                    break
                except Exception as exc:
                    last_err = exc
                    continue
        if not browser:
            raise RuntimeError(f"No supported browser could be launched. Last error: {last_err}")

        is_chromium = browser.browser_type.name == "chromium"
        context = await browser.new_context(
            no_viewport=False if HEADLESS else is_chromium,
            viewport={"width": 1920, "height": 1080} if (HEADLESS or not is_chromium) else None,
        )
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)
        page = await context.new_page()
        await page.goto(Config.BASE_URL, wait_until="domcontentloaded")
        yield page
        await page.close()
        await context.close()
        await browser.close()


@pytest.fixture(scope="session")
def login_page(page):
    return LoginPage(page)


@pytest.fixture(scope="session")
def dashboard_page(page):
    return DashboardPage(page)


@pytest.fixture(scope="session")
def admin_page(page):
    return AdminPage(page)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    html_path = getattr(session.config.option, "htmlpath", None)
    if not html_path:
        return
    report_uri = pathlib.Path(html_path).resolve().as_uri()
    print(f"\n\n📊 Test Report (Ctrl/Cmd + Click to open in Chrome):\n{report_uri}\n")
