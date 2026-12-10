from pages.base_page import BasePage


class DashboardPage(BasePage):
    DASHBOARD_HEADER = "h6.oxd-topbar-header-breadcrumb-module"
    ADMIN_MENU = "//aside//span[text()='Admin']"

    async def click_admin_menu(self):
        await self.actions.click_on_element(self.ADMIN_MENU)

    async def navigate_to_admin(self):
        if "/admin/viewSystemUsers" not in self.page.url:
            await self.click_admin_menu()
            await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Admin")
