from pages.base_page import BasePage
from pages.dashboard_page import DashboardPage
from utils.test_data import JobCategoryData


class JobCategoriesPage(BasePage):
    TOPBAR_MENU = "//nav[@aria-label='Topbar Menu']//span[contains(normalize-space(),'{}')]"
    TOPBAR_SUBMENU = "//nav[@aria-label='Topbar Menu']//a[normalize-space()='{}']"
    SECTION_HEADER = "//h6[normalize-space()='Job Categories']"
    NEXT_PAGE_BUTTON = "//ul[contains(@class,'oxd-pagination__ul')]//button[.//i[contains(@class,'bi-chevron-right')]]"
    INPUT_BY_LABEL = "//label[normalize-space()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//input"
    FIELD_ERROR_BY_LABEL = "//label[normalize-space()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//span[contains(@class,'oxd-input-field-error-message')]"
    TABLE_ROW_BY_NAME = "//div[@role='row'][.//div[normalize-space()='{}']]"
    ROW_ACTION_BY_NAME = "//div[@role='row'][.//div[normalize-space()='{}']]//i[contains(@class,'{}')]"
    ROW_CHECKBOX_BY_NAME = "//div[@role='row'][.//div[normalize-space()='{}']]//div[contains(@class,'oxd-checkbox-wrapper')]//span[contains(@class,'oxd-checkbox-input')]"
    ROW_CHECKBOX_INPUT_BY_NAME = "//div[@role='row'][.//div[normalize-space()='{}']]//input[@type='checkbox']"

    def __init__(self, page):
        super().__init__(page)
        self.dashboard = DashboardPage(page)

    async def navigate_to_job_categories(self):
        if "/admin/jobCategory" not in self.page.url:
            await self.dashboard.click_admin_menu()
            await self.actions.click_on_element(self._locator(self.TOPBAR_MENU, "Job"))
            await self.actions.click_on_element(self._locator(self.TOPBAR_SUBMENU, "Job Categories"))
            await self.asserts.assert_url("/admin/jobCategory", exact=False)
        await self.asserts.assert_visible(self.SECTION_HEADER)
        await self.wait_for_loader()

    async def open_add_form(self):
        await self.actions.click_on_element(self.ADD_BUTTON)
        await self.wait_for_loader()

    async def open_edit_form(self, category_name: str):
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_NAME, category_name, "bi-pencil-fill"))
        await self.wait_for_loader()
        await self.actions.waits.wait_for_input_populated(self._locator(self.INPUT_BY_LABEL, JobCategoryData.FIELD_NAME), category_name)

    async def enter_category_name(self, name: str):
        await self.actions.enter_text(self._locator(self.INPUT_BY_LABEL, JobCategoryData.FIELD_NAME), name)

    async def verify_name_negative(self, invalid_name: str, expected_error: str):
        await self.enter_category_name(invalid_name)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, JobCategoryData.FIELD_NAME, exact=False)

    async def verify_category_visible(self, category_name: str):
        row = self.actions.find_locator(self._locator(self.TABLE_ROW_BY_NAME, category_name))
        if not await row.is_visible() and await self.actions.find_locator(self.NEXT_PAGE_BUTTON).is_visible():
            await self.actions.click_on_element(self.NEXT_PAGE_BUTTON)
            await self.wait_for_loader()
        await self.asserts.assert_visible(self.TABLE_ROW_BY_NAME, category_name)

    async def verify_category_not_visible(self, category_name: str):
        await self.asserts.assert_not_visible(self.TABLE_ROW_BY_NAME, category_name)

    async def create_job_category(self, category_name: str = None) -> str:
        target_name = category_name or JobCategoryData.random_category_name()
        await self.open_add_form()
        await self.enter_category_name(target_name)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, JobCategoryData.MSG_SAVED)
        await self.asserts.assert_url("/admin/jobCategory", exact=False)
        await self.wait_for_loader()
        await self.verify_category_visible(target_name)
        return target_name

    async def update_job_category(self, current_name: str, new_name: str = None) -> str:
        target_name = new_name or JobCategoryData.random_category_name("UpdCat")
        await self.open_edit_form(current_name)
        await self.enter_category_name(target_name)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, JobCategoryData.MSG_UPDATED)
        await self.asserts.assert_url("/admin/jobCategory", exact=False)
        await self.wait_for_loader()
        await self.verify_category_visible(target_name)
        return target_name

    async def cancel_delete_job_category(self, category_name: str):
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_NAME, category_name, "bi-trash"))
        await self.asserts.assert_visible(self.CANCEL_DELETE_BUTTON)
        await self.actions.click_on_element(self.CANCEL_DELETE_BUTTON)
        await self.verify_category_visible(category_name)

    async def delete_job_category(self, category_name: str):
        trash_btn = self.actions.find_locator(self._locator(self.ROW_ACTION_BY_NAME, category_name, "bi-trash"))
        if await trash_btn.is_visible():
            await trash_btn.click()
            await self.actions.click_on_element(self.CONFIRM_DELETE_BUTTON)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, JobCategoryData.MSG_DELETED)
            await self.wait_for_loader()
            await self.verify_category_not_visible(category_name)

    async def cancel_delete_multiple_job_categories(self, category_names: list[str]):
        for name in category_names:
            await self.actions.click_on_element(self._locator(self.ROW_CHECKBOX_BY_NAME, name))
        await self.asserts.assert_visible(self.DELETE_SELECTED_BUTTON)
        await self.actions.click_on_element(self.DELETE_SELECTED_BUTTON)
        await self.asserts.assert_visible(self.CANCEL_DELETE_BUTTON)
        await self.actions.click_on_element(self.CANCEL_DELETE_BUTTON)
        for name in category_names:
            await self.verify_category_visible(name)

    async def delete_multiple_job_categories(self, category_names: list[str]) -> None:
        if not category_names:
            return
        selected_any = False
        for name in category_names:
            checkbox_input = self.actions.find_locator(self._locator(self.ROW_CHECKBOX_INPUT_BY_NAME, name))
            checkbox_span = self.actions.find_locator(self._locator(self.ROW_CHECKBOX_BY_NAME, name))
            if await checkbox_span.is_visible():
                if not await checkbox_input.is_checked():
                    await checkbox_span.click()
                selected_any = True
        if selected_any:
            await self.asserts.assert_visible(self.DELETE_SELECTED_BUTTON)
            await self.actions.click_on_element(self.DELETE_SELECTED_BUTTON)
            await self.actions.click_on_element(self.CONFIRM_DELETE_BUTTON)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, JobCategoryData.MSG_DELETED)
            await self.wait_for_loader()
