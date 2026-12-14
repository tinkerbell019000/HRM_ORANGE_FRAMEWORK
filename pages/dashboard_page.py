from playwright.async_api import Page
from pages.base_page import BasePage

from utils.test_data import AdminData, AppRoute, ButtonText

class DashboardPage(BasePage):
    def __init__(self, page: Page):
        BasePage.__init__(self, page)
        self.DASHBOARD_HEADER = "//header//span/h6[not(preceding-sibling::h6)]"

    async def navigate_to_admin(self):
        if "/admin/viewSystemUsers" not in self.page.url:
            await self.click_side_menu("Admin")
            await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Admin")

    
        if AppRoute.ADMIN_USERS not in self.page.url:
            await self.click_side_menu(AdminData.MENU_ADMIN)
            await self.asserts.assert_url(AppRoute.ADMIN_USERS, exact=False)
        await self.wait_for_page_ready(self.DASHBOARD_HEADER)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, AdminData.HEADER_ADMIN)
        await self.wait_for_loader()
        await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)