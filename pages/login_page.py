from config.config import Config
from pages.base_page import BasePage
from pages.dashboard_page import DashboardPage


class LoginPage(BasePage):
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = ".oxd-alert-content-text"
    USER_DROPDOWN = "span.oxd-userdropdown-tab"
    LOGOUT_LINK = "a[href='/web/index.php/auth/logout']"
    AUTH_READY = "input[name='username'], span.oxd-userdropdown-tab"

    async def _wait_for_auth_state(self):
        await self.actions.find_locator(self.AUTH_READY).first.wait_for(state="visible", timeout=Config.DEFAULT_TIMEOUT)

    async def login(self, username: str | None = None, password: str | None = None) -> None:
        user = username if username is not None else Config.USERNAME
        pwd = password if password is not None else Config.PASSWORD
        await self.asserts.assert_visible(self.USERNAME_INPUT)
        await self.actions.enter_text(self.USERNAME_INPUT, user)
        await self.actions.enter_text(self.PASSWORD_INPUT, pwd)
        await self.actions.click_on_element(self.LOGIN_BUTTON)

    async def verify_login_success(self) -> None:
        await self.asserts.assert_url("/dashboard/index", exact=False)
        header = self.actions.find_locator(DashboardPage.DASHBOARD_HEADER)
        try:
            await header.wait_for(state="visible", timeout=10000)
        except Exception:
            await self.page.reload(wait_until="domcontentloaded")
        await self.asserts.assert_text(DashboardPage.DASHBOARD_HEADER, "Dashboard")

    async def logout(self) -> None:
        await self.actions.click_on_element(self.USER_DROPDOWN)
        await self.actions.click_on_element(self.LOGOUT_LINK)
        await self.asserts.assert_visible(self.USERNAME_INPUT)

    async def ensure_logged_in(self) -> None:
        if "/auth/login" in self.page.url or self.page.url == "about:blank":
            if self.page.url == "about:blank":
                await self.actions.open_website(Config.BASE_URL)
        await self._wait_for_auth_state()
        if not await self.actions.find_locator(self.USER_DROPDOWN).is_visible():
            await self.login()
            await self.verify_login_success()

    async def ensure_logged_out(self) -> None:
        await self._wait_for_auth_state()
        if await self.actions.find_locator(self.USER_DROPDOWN).is_visible():
            await self.logout()
        await self.asserts.assert_visible(self.USERNAME_INPUT)
