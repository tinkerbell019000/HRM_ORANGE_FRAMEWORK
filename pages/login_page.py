from config.config import Config
from pages.base_page import BasePage


class LoginPage(BasePage):
    
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = ".oxd-alert-content-text"
    DASHBOARD_HEADER = "h6.oxd-topbar-header-breadcrumb-module"

    async def open(self):
        await self.actions.navigate(Config.BASE_URL)
        await self.asserts.assert_visible(self.USERNAME_INPUT)

    async def login(self):
        await self.actions.wait_and_fill(self.USERNAME_INPUT, Config.USERNAME)
        await self.actions.wait_and_fill(self.PASSWORD_INPUT, Config.PASSWORD)
        await self.actions.wait_and_click(self.LOGIN_BUTTON)

    async def verify_login_success(self):
        await self.asserts.assert_url("/dashboard/index", exact=False)
        await self.asserts.assert_visible(self.DASHBOARD_HEADER)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Dashboard")