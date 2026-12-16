import pathlib

from config.config import Config
from pages.base_page import BasePage
from utils.test_data import AdminData, AppRoute

AUTH_STATE_PATH = pathlib.Path(".auth/admin_state.json")


class LoginPage(BasePage):
    def _init_locators(self):
        self.USERNAME_INPUT = "input[name='username']"
        self.PASSWORD_INPUT = "input[name='password']"
        self.LOGIN_BUTTON = "button[type='submit']"
        self.ERROR_ALERT = "[role='alert']"
        self.USER_DROPDOWN = "header li span:has(img)"
        self.LOGOUT_LINK = "a[href*='/auth/logout']"
        self.AUTH_READY = "input[name='username'], header li span:has(img)"

    async def _wait_for_auth_state(self):
        await self.page.wait_for_load_state("domcontentloaded")
        await self.actions.waits.wait_for_first_element_visible(self.AUTH_READY, timeout=45000)

    async def _wait_for_login_form_ready(self):
        await self.wait_for_page_ready(self.USERNAME_INPUT)
        await self.actions.waits.wait_for_element_visible(self.PASSWORD_INPUT)
        await self.actions.waits.wait_for_element_visible(self.LOGIN_BUTTON)

    async def login(self, username: str | None = None, password: str | None = None):
        if username is None or password is None:
            Config.validate_credentials()
        user = username if username is not None else Config.USERNAME
        pwd = password if password is not None else Config.PASSWORD
        await self._wait_for_login_form_ready()
        await self.actions.enter_text(self.USERNAME_INPUT, user)
        await self.actions.enter_text(self.PASSWORD_INPUT, pwd)
        await self.actions.click_on_element(self.LOGIN_BUTTON)

    async def verify_login_success(self):
        await self.asserts.assert_url(AppRoute.DASHBOARD, exact=False, timeout=45000)
        await self.wait_for_page_ready(self.DASHBOARD_HEADER)
        await self.actions.waits.wait_for_element_visible(self.USER_DROPDOWN)
        await self.actions.waits.wait_for_element_visible(self.SIDE_MENU_ITEM, AdminData.MENU_ADMIN)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Dashboard")

    async def logout(self):
        await self.actions.click_on_element(self.USER_DROPDOWN)
        await self.actions.click_on_element(self.LOGOUT_LINK)
        await self._wait_for_login_form_ready()

    async def ensure_logged_in(self):
        if Config.BASE_URL not in self.page.url:
            await self.actions.open_website(Config.url(AppRoute.LOGIN))
        await self._wait_for_auth_state()
        if not await self.actions.is_element_visible(self.USER_DROPDOWN):
            await self.login()
            await self.verify_login_success()
        AUTH_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
        await self.page.context.storage_state(path=str(AUTH_STATE_PATH))

    async def ensure_logged_out(self):
        if Config.BASE_URL not in self.page.url:
            await self.actions.open_website(Config.url(AppRoute.LOGIN))
        await self._wait_for_auth_state()
        if await self.actions.is_element_visible(self.USER_DROPDOWN):
            await self.logout()
        elif AppRoute.LOGIN not in self.page.url:
            await self.actions.open_website(Config.url(AppRoute.LOGIN))
        await self._wait_for_login_form_ready()
