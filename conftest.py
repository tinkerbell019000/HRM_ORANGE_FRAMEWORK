import os
import pathlib
import pytest
import pytest_asyncio
from playwright.async_api import async_playwright
from config.config import Config
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from pages.admin_page import AdminPage
from utils.test_data import AppRoute


HEADLESS = os.getenv("HEADLESS", str(getattr(Config, "HEADLESS", False))).lower() == "true"

@@ -54,28 +56,28 @@
        )
        context.set_default_timeout(Config.DEFAULT_TIMEOUT)
        page = await context.new_page()
        await page.goto(Config.BASE_URL, wait_until="domcontentloaded")
        await page.goto(Config.url(AppRoute.LOGIN), wait_until="domcontentloaded")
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