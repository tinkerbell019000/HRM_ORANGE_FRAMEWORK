import asyncio
import os
import pathlib

import pytest
import pytest_asyncio
from playwright.async_api import async_playwright

from config.config import Config
from pages.admin_page import AdminPage
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from utils.test_data import AppRoute
from utils.waits import Waits

HEADLESS = os.getenv("HEADLESS", str(getattr(Config, "HEADLESS", False))).lower() == "true"
BASE_CHROMIUM_ARGS = ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu", "--disable-extensions", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--window-size=1920,1080", "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"]
CHROMIUM_ARGS = BASE_CHROMIUM_ARGS if HEADLESS else [*BASE_CHROMIUM_ARGS, "--start-maximized"]

BROWSER_CONFIGS = {"chrome": {"type": "chromium", "kwargs": {"headless": HEADLESS, "args": CHROMIUM_ARGS}}, "chromium": {"type": "chromium", "kwargs": {"headless": HEADLESS, "args": CHROMIUM_ARGS}}, "edge": {"type": "chromium", "kwargs": {"channel": "msedge", "headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150, "args": CHROMIUM_ARGS}}, "firefox": {"type": "firefox", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}, "webkit": {"type": "webkit", "kwargs": {"headless": HEADLESS, "slow_mo": 0 if HEADLESS else 150}}}


async def _launch_browser(playwright):
    requested = (os.getenv("BROWSER") or getattr(Config, "BROWSER", "chrome")).strip().lower()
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
        try:
            for attempt in range(1, 4):
                context = await browser.new_context(viewport={"width": 1920, "height": 1080})
                context.set_default_timeout(max(Config.DEFAULT_TIMEOUT, 45000))
                context.set_default_navigation_timeout(max(Config.NAVIGATION_TIMEOUT, 60000))
                setup_page = await context.new_page()
                try:
                    await LoginPage(setup_page).actions.open_website(await Config.url(AppRoute.LOGIN))
                    await LoginPage(setup_page).ensure_logged_in()
                    return await context.storage_state()
                except Exception:
                    if attempt == 3:
                        raise
                finally:
                    await context.close()
        finally:
            await browser.close()


def pytest_configure(config):
    if not hasattr(config, "workerinput"):
        config._shared_auth_state = asyncio.run(_fetch_auth_state())


def pytest_configure_node(node):
    node.workerinput["auth_state"] = node.config._shared_auth_state


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def authenticated_page(request):
    worker_input = getattr(request.config, "workerinput", {})
    auth_state = worker_input.get("auth_state") or getattr(request.config, "_shared_auth_state", None)
    async with async_playwright() as p:
        browser = await _launch_browser(p)
        is_chromium = browser.browser_type.name == "chromium"
        context = await browser.new_context(storage_state=auth_state, no_viewport=False if HEADLESS else is_chromium, viewport={"width": 1920, "height": 1080} if (HEADLESS or not is_chromium) else None)
        context.set_default_timeout(max(Config.DEFAULT_TIMEOUT, 45000))
        context.set_default_navigation_timeout(max(Config.NAVIGATION_TIMEOUT, 60000))
        await context.route("**/*.{png,jpg,jpeg,gif,webp}", lambda route: route.abort())
        active_page = await context.new_page()
        target_url = await Config.url(AppRoute.DASHBOARD if auth_state else AppRoute.LOGIN)
        await active_page.goto(target_url)
        await Waits(active_page).wait_for_dom_loaded()
        yield active_page
        await active_page.close()
        await context.close()
        await browser.close()


@pytest.fixture(scope="session")
def login_page(authenticated_page):
    return LoginPage(authenticated_page)


@pytest.fixture(scope="session")
def dashboard_page(authenticated_page):
    return DashboardPage(authenticated_page)


@pytest.fixture(scope="session")
def admin_page(authenticated_page):
    return AdminPage(authenticated_page)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    if hasattr(session.config, "workerinput"):
        return
    html_path = getattr(session.config.option, "htmlpath", None)
    if not html_path:
        return
    report_uri = pathlib.Path(html_path).resolve().as_uri()
    print(f"\n\n📊 Test Report (Ctrl/Cmd + Click to open in Chrome):\n{report_uri}\n")
