from pages.base_page import BasePage
from utils.test_data import AdminData, AppRoute, ButtonText

class DashboardPage(BasePage):
    async def navigate_to_admin(self):
        if AppRoute.ADMIN_USERS not in self.page.url:
            await self.click_side_menu(AdminData.MENU_ADMIN)
            await self.asserts.assert_url(AppRoute.ADMIN_USERS, exact=False)
        await self.wait_for_page_ready(self.DASHBOARD_HEADER)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, AdminData.HEADER_ADMIN)
        await self.wait_for_loader()
        await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)
