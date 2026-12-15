from pages.base_page import BasePage
from utils.test_data import AppRoute


class DashboardPage(BasePage):
    async def navigate_to_admin(self):
        await self.navigate_to_route(AppRoute.ADMIN_USERS)
