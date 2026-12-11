from playwright.async_api import Page
from pages.base_page import BasePage


class DashboardPage(BasePage):
    def __init__(self, page: Page):
        BasePage.__init__(self, page)
        self.DASHBOARD_HEADER = "//header//span/h6[not(preceding-sibling::h6)]"

    async def navigate_to_admin(self):
        if "/admin/viewSystemUsers" not in self.page.url:
            await self.click_side_menu("Admin")
            await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Admin")

    