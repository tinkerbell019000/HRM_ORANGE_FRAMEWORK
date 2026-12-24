import asyncio
import os
import pathlib

import pytest
import pytest_asyncio
from playwright.async_api import async_playwright

from config.config import Config
from pages.admin_page import AdminPage
from pages.dashboard_page import DashboardPage
from pages.job_category_page import JobCategoryPage
from pages.login_page import LoginPage
from utils.test_data import AppRoute

HEADLESS = os.getenv("HEADLESS", str(getattr(Config, "HEADLESS", False))).lower() == "true"
CHROMIUM_ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--disable-extensions", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--start-maximized"]
BROWSER_CONFIGS = {"chrome": {"type": "chromium", "kwargs": {"headless": HEADLESS, "args": CHROMIUM_ARGS}}, "edge": {"type": "chromium", "kwargs": {"channel": "msedge", "headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150, "args": CHROMIUM_ARGS}}, "firefox": {"type": "firefox", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}, "webkit": {"type": "webkit", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}}


async def _launch_browser(playwright):
    requested = os.getenv("BROWSER", getattr(Config, "BROWSER", "chrome")).lower()
    last_err = None
    for name in dict.fromkeys([requested, "chrome"]):
        if cfg := BROWSER_CONFIGS.get(name):
            try:
                return await getattr(playwright, cfg["type"]).launch(**cfg["kwargs"])
            except Exception as exc:
                last_err = exc
    raise RuntimeError(f"No supported browser could be launched. Last error: {last_err}")


async def _fetch_auth_state() -> dict:
    async with async_playwright() as p:
        browser = await _launch_browser(p)
        context = await browser.new_context()
        setup_page = await context.new_page()
        await LoginPage(setup_page).actions.open_website(Config.url(AppRoute.LOGIN))
        await LoginPage(setup_page).ensure_logged_in()
        state = await context.storage_state()
        await context.close()
        await browser.close()
        return state


async def pytest_configure(config):
    if not hasattr(config, "workerinput"):
        config._shared_auth_state = asyncio.run(_fetch_auth_state())


async def pytest_configure_node(node):
    node.workerinput["auth_state"] = node.config._shared_auth_state


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def authenticated_page(request):
    worker_input = getattr(request.config, "workerinput", {})
    auth_state = worker_input.get("auth_state") or getattr(request.config, "_shared_auth_state", None)
    async with async_playwright() as p:
        browser = await _launch_browser(p)
        is_chromium = browser.browser_type.name == "chromium"
        context = await browser.new_context(storage_state=auth_state, no_viewport=False if HEADLESS else is_chromium, viewport={"width": 1920, "height": 1080} if (HEADLESS or not is_chromium) else None)
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)
        context.set_default_navigation_timeout(Config.NAVIGATION_TIMEOUT)
        await context.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf}", lambda route: route.abort())
        active_page = await context.new_page()
        await active_page.goto(await Config.url(AppRoute.DASHBOARD if auth_state else AppRoute.LOGIN), wait_until="domcontentloaded")
        yield active_page
        await active_page.close()
        await context.close()
        await browser.close()


@pytest.fixture(scope="session")
async def login_page(authenticated_page):
    return LoginPage(authenticated_page)


@pytest.fixture(scope="session")
async def dashboard_page(authenticated_page):
    return DashboardPage(authenticated_page)


@pytest.fixture(scope="session")
async def admin_page(authenticated_page):
    return AdminPage(authenticated_page)


@pytest.fixture(scope="session")
async def job_category_page(authenticated_page):
    return JobCategoryPage(authenticated_page)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, "workerinput"):
        return
    html_path = getattr(session.config.option, "htmlpath", None)
    if not html_path:
        return
    report_uri = pathlib.Path(html_path).resolve().as_uri()
    print(f"\n\n📊 Test Report (Ctrl/Cmd + Click to open in Chrome):\n{report_uri}\n")
