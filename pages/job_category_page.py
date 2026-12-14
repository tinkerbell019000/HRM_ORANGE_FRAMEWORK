from pages.base_page import BasePage
from utils.logger import get_logger
from utils.test_data import (
    ApiEndpoint,
    AppRoute,
    ButtonText,
    JobCategoryData,
    ToastMessage,
    ValidationMessage,
)

logger = get_logger(__name__)

class JobCategoryPage(BasePage):
    def _init_locators(self):
        self.TOP_NAV_TAB = "header nav span:text-is('{}')"
        self.TOP_NAV_OPTION = "header nav a:text-is('{}')"
        self.SECTION_HEADER = "h6:text-is('{}')"
        self.INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input"
        self.FIELD_ERROR_BY_LABEL = "div:has(> label:text-is('{}')) ~ span"
        self.TABLE_ROW_BY_TEXT = "[role='row']:has-text('{}')"
        self.ROW_CHECKBOX_BY_TEXT = "[role='row']:has-text('{}') input[type='checkbox'] + span"
        self.ROW_ACTION_BUTTON = "[role='row']:has-text('{}') button:{}-of-type"

    async def _wait_for_categories_page_ready(self):
        await self.wait_for_page_ready(self.SECTION_HEADER, JobCategoryData.HEADER_JOB_CATEGORIES)
        await self.asserts.assert_text(self.SECTION_HEADER, JobCategoryData.HEADER_JOB_CATEGORIES, JobCategoryData.HEADER_JOB_CATEGORIES)
        await self.wait_for_loader()
        await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)

    async def navigate_to_job_categories(self):
        if AppRoute.JOB_CATEGORY not in self.page.url:
            logger.info("Navigating to Admin -> Job -> Job Categories")
            await self.click_side_menu(JobCategoryData.MENU_ADMIN)
            await self.actions.click_on_element(self.TOP_NAV_TAB, JobCategoryData.TOP_NAV_JOB)
            async with self.page.expect_response(lambda res: ApiEndpoint.JOB_CATEGORIES in res.url and res.status == 200):
                await self.actions.click_on_element(self.TOP_NAV_OPTION, JobCategoryData.SUB_MENU_JOB_CATEGORIES)
            await self.asserts.assert_url(AppRoute.JOB_CATEGORY, exact=False)
        await self._wait_for_categories_page_ready()

    async def open_add_category_form(self):
        await self.click_button(ButtonText.ADD)
        await self.wait_for_page_ready(self.INPUT_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.actions.waits.wait_for_element_visible(self.SUBMIT_BUTTON)

    async def open_edit_category_form(self, category_name: str):
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, category_name)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, category_name, "last")
        await self.wait_for_page_ready(self.INPUT_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, category_name, JobCategoryData.FIELD_NAME)
        await self.actions.waits.wait_for_element_visible(self.SUBMIT_BUTTON)

    async def enter_category_name(self, name: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, name, JobCategoryData.FIELD_NAME)

    async def verify_name_negative(self, invalid_name: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.enter_category_name(invalid_name)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, JobCategoryData.FIELD_NAME, exact=False)

    async def create_job_category(self, category_name: str = None) -> str:
        target_name = category_name or JobCategoryData.random_category_name()
        logger.info(f"Creating job category: {target_name}")
        await self.open_add_category_form()
        await self.enter_category_name(target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.SAVED)
        await self.asserts.assert_url(AppRoute.JOB_CATEGORY, exact=False)
        await self._wait_for_categories_page_ready()
        return target_name

    async def update_job_category(self, current_name: str, new_name: str = None) -> str:
        target_name = new_name or JobCategoryData.random_category_name("UpdCat")
        logger.info(f"Updating job category '{current_name}' -> '{target_name}'")
        await self.open_edit_category_form(current_name)
        await self.enter_category_name(target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.UPDATED)
        await self.asserts.assert_url(AppRoute.JOB_CATEGORY, exact=False)
        await self._wait_for_categories_page_ready()
        return target_name

    async def verify_category_in_table(self, category_name: str):
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, category_name)

    async def verify_category_not_in_table(self, category_name: str):
        await self.asserts.assert_not_visible(self.TABLE_ROW_BY_TEXT, category_name)

    async def cancel_delete_job_category(self, category_name: str):
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, category_name)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, category_name, "first")
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.click_button(ButtonText.CANCEL_DELETE)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, category_name)

    async def delete_job_category(self, category_name: str):
        if not category_name:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_job_categories()
        if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, category_name):
            logger.info(f"Deleting job category: {category_name}")
            await self.actions.click_on_element(self.ROW_ACTION_BUTTON, category_name, "first")
            await self.click_button(ButtonText.CONFIRM_DELETE)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
            await self._wait_for_categories_page_ready()

    async def delete_multiple_job_categories(self, category_names: list[str]):
        if not category_names:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_job_categories()
        selected_any = False
        for name in category_names:
            if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, name):
                await self.actions.click_on_element(self.ROW_CHECKBOX_BY_TEXT, name)
                selected_any = True
        if selected_any and await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.DELETE_SELECTED):
            logger.info(f"Bulk deleting job categories: {category_names}")
            await self.click_button(ButtonText.CONFIRM_DELETE)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
            await self._wait_for_categories_page_ready()
