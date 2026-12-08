from config.config import Config
from pages.base_page import BasePage
from pages.dashboard_page import DashboardPage

class LoginPage(BasePage):
    
    USERNAME_INPUT = "input[name='username']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = ".oxd-alert-content-text"
    USER_DROPDOWN = "span.oxd-userdropdown-tab"
    LOGOUT_LINK = "//a[text()='Logout']"

    async def login(self):
        await self.asserts.assert_visible(self.USERNAME_INPUT)
        await self.actions.enter_text(self.USERNAME_INPUT, Config.USERNAME)
        await self.actions.enter_text(self.PASSWORD_INPUT, Config.PASSWORD)
        await self.actions.click_on_element(self.LOGIN_BUTTON)

    async def verify_login_success(self):
        await self.asserts.assert_url("/dashboard/index", exact=False)
        await self.asserts.assert_visible(DashboardPage.DASHBOARD_HEADER)
        await self.asserts.assert_text(DashboardPage.DASHBOARD_HEADER, "Dashboard")

    async def logout(self):
        await self.actions.click_on_element(self.USER_DROPDOWN)
        await self.actions.click_on_element(self.LOGOUT_LINK)
        await self.asserts.assert_visible(self.USERNAME_INPUT)
        
    async def ensure_logged_out(self):
        if await self.actions.find_locator(self.USER_DROPDOWN).is_visible():
            await self.logout()
        else:
            await self.actions.open_website(Config.BASE_URL)
            await self.asserts.assert_visible(self.USERNAME_INPUT)