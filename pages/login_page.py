from config.config import Config
from pages.base_page import BasePage
from utils.test_data import AppRoute


class LoginPage(BasePage):
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = "[role='alert']"
    USER_DROPDOWN = "header ul li span"
    LOGOUT_LINK = "a[href*='/auth/logout']"

    async def _wait_for_login_form_ready(self):
        await self.wait_for_page_ready(self.USERNAME_INPUT)

    async def login(self, username: str | None = None, password: str | None = None):
        if username is None or password is None:
            await Config.validate_credentials()
        user = username if username is not None else Config.USERNAME
        pwd = password if password is not None else Config.PASSWORD
        await self._wait_for_login_form_ready()
        await self.actions.enter_text(self.USERNAME_INPUT, user)
        await self.actions.enter_text(self.PASSWORD_INPUT, pwd)
        await self.actions.click_on_element(self.LOGIN_BUTTON)

    async def verify_login_success(self):
        await self.asserts.assert_url(AppRoute.DASHBOARD, exact=False, timeout=45000)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Dashboard")

    async def logout(self):
        await self.actions.click_on_element(self.USER_DROPDOWN)
        await self.actions.click_on_element(self.LOGOUT_LINK)
        await self._wait_for_login_form_ready()

    async def ensure_logged_in(self):
        if AppRoute.LOGIN in self.page.url or Config.BASE_URL not in self.page.url:
            await self.actions.open_website(await Config.url(AppRoute.DASHBOARD))
        if AppRoute.LOGIN in self.page.url:
            await self.login()
            await self.verify_login_success()

    async def ensure_logged_out(self):
        await self.page.context.clear_cookies()
        await self.actions.open_website(await Config.url(AppRoute.LOGIN))
        await self._wait_for_login_form_ready()
