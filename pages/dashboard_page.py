from pages.base_page import BasePage
from utils.test_data import AdminData


class DashboardPage(BasePage):
    async def navigate_to_admin(self):
        await self.click_side_menu(AdminData.MENU_ADMIN)
        await self.wait_for_loader()
