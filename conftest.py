import json
import os
import pathlib

import pytest
import pytest_asyncio
from playwright.async_api import async_playwright

from config.config import Config
from pages.admin_page import AdminPage
from pages.dashboard_page import DashboardPage
from pages.job_category_page import JobCategoryPage
from pages.job_title_page import JobTitlePage
from pages.login_page import LoginPage
from pages.pay_grade_page import PayGradePage
from utils.test_data import AppRoute

HEADLESS = os.getenv("HEADLESS", str(getattr(Config, "HEADLESS", False))).lower() == "true"
AUTH_STATE_PATH = pathlib.Path(".auth/admin_state.json")
BROWSER_CONFIGS = {"chrome": {"type": "chromium", "kwargs": {"headless": HEADLESS, "args": ["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"]}}, "edge": {"type": "chromium", "kwargs": {"channel": "msedge", "headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150, "args": ["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"]}}, "firefox": {"type": "firefox", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}, "webkit": {"type": "webkit", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}}


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def page():
    requested = os.getenv("BROWSER", getattr(Config, "BROWSER", "chrome")).lower()
    candidates = [requested, "chrome"] if requested != "chrome" else ["chrome"]
    async with async_playwright() as p:
        browser = None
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
        context = await browser.new_context(no_viewport=False if HEADLESS else is_chromium, viewport={"width": 1920, "height": 1080} if (HEADLESS or not is_chromium) else None)
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)
        context.set_default_navigation_timeout(Config.NAVIGATION_TIMEOUT)
        if HEADLESS:
            await context.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf}", lambda route: route.abort())
        if AUTH_STATE_PATH.exists():
            try:
                state = json.loads(AUTH_STATE_PATH.read_text(encoding="utf-8"))
                if cookies := state.get("cookies"):
                    await context.add_cookies(cookies)
            except Exception:
                pass
        active_page = await context.new_page()
        await active_page.goto(Config.url(AppRoute.LOGIN), wait_until="domcontentloaded")
        yield active_page
        await active_page.close()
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


@pytest.fixture(scope="session")
def job_category_page(page):
    return JobCategoryPage(page)


@pytest.fixture(scope="session")
def job_title_page(page):
    return JobTitlePage(page)


@pytest.fixture(scope="session")
def pay_grade_page(page):
    return PayGradePage(page)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, "workerinput"):
        return
    if AUTH_STATE_PATH.exists():
        AUTH_STATE_PATH.unlink(missing_ok=True)
    html_path = getattr(session.config.option, "htmlpath", None)
    if not html_path:
        return
    report_uri = pathlib.Path(html_path).resolve().as_uri()
    print(f"\n\n📊 Test Report (Ctrl/Cmd + Click to open in Chrome):\n{report_uri}\n")
