from playwright.async_api import Page
from config.config import Config
from pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page):
        BasePage.__init__(self, page)
        self.USERNAME_INPUT = "input[name='username']"
        self.PASSWORD_INPUT = "input[name='password']"
        self.LOGIN_BUTTON = "button[type='submit']"
        self.ERROR_ALERT = "[role='alert']"
        self.USER_DROPDOWN = "//header//li//span[./img]"
        self.LOGOUT_LINK = "a[href='/web/index.php/auth/logout']"
        self.AUTH_READY = "//input[@name='username'] | //header//li//span[./img]"
        self.DASHBOARD_HEADER = "//header//span/h6[not(preceding-sibling::h6)]"

    async def _wait_for_auth_state(self):
        await self.actions.waits.wait_for_first_element_visible(self.AUTH_READY)

    async def login(self, username: str | None = None, password: str | None = None):
        user = username if username is not None else Config.USERNAME
        pwd = password if password is not None else Config.PASSWORD
        await self.asserts.assert_visible(self.USERNAME_INPUT)
        await self.actions.enter_text(self.USERNAME_INPUT, user)
        await self.actions.enter_text(self.PASSWORD_INPUT, pwd)
        await self.actions.click_on_element(self.LOGIN_BUTTON)

    async def verify_login_success(self):
        await self.asserts.assert_url("/dashboard/index", exact=False)
        try:
            await self.actions.waits.wait_for_element_visible(self.DASHBOARD_HEADER, timeout=10000)
        except Exception:
            await self.page.reload(wait_until="domcontentloaded")
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Dashboard")

    async def logout(self):
        await self.actions.click_on_element(self.USER_DROPDOWN)
        await self.actions.click_on_element(self.LOGOUT_LINK)
        await self.asserts.assert_visible(self.USERNAME_INPUT)

    async def ensure_logged_in(self):
        if self.page.url == "about:blank":
            await self.actions.open_website(Config.BASE_URL)
        await self._wait_for_auth_state()
        if not await self.actions.is_element_visible(self.USER_DROPDOWN):
            await self.login()
            await self.verify_login_success()

    async def ensure_logged_out(self):
        await self._wait_for_auth_state()
        if await self.actions.is_element_visible(self.USER_DROPDOWN):
            await self.logout()
        await self.actions.open_website(Config.BASE_URL)
        await self.asserts.assert_visible(self.USERNAME_INPUT)
