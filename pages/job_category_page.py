from pages.base_page import BasePage
from utils.logger import get_logger
from utils.test_data import AppRoute, ButtonText, JobCategoryData, ToastMessage, ValidationMessage

logger = get_logger(__name__)


class JobCategoryPage(BasePage):
    async def navigate_to_job_categories(self):
        await self.navigate_to_route(AppRoute.JOB_CATEGORY)

    async def open_add_category_form(self):
        await self.click_button(ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, JobCategoryData.FIELD_NAME)

    async def open_edit_category_form(self, category_name: str):
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, category_name)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, category_name, "last")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, category_name, JobCategoryData.FIELD_NAME)

    async def enter_category_name(self, name: str):
        await self.enter_field_by_label(JobCategoryData.FIELD_NAME, name)

    async def verify_name_negative(self, invalid_name: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.verify_field_negative(JobCategoryData.FIELD_NAME, invalid_name, expected_error)

    async def create_job_category(self, category_name: str = None) -> str:
        target_name = category_name or JobCategoryData.random_category_name()
        logger.info(f"Creating job category: {target_name}")
        await self.open_add_category_form()
        await self.enter_category_name(target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.SAVED)
        await self.wait_for_table_page_ready()
        return target_name

    async def update_job_category(self, current_name: str, new_name: str = None) -> str:
        target_name = new_name or JobCategoryData.random_category_name("UpdCat")
        logger.info(f"Updating job category '{current_name}' -> '{target_name}'")
        await self.open_edit_category_form(current_name)
        await self.enter_category_name(target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobCategoryData.FIELD_NAME)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.UPDATED)
        await self.wait_for_table_page_ready()
        return target_name

    async def verify_category_in_table(self, category_name: str):
        await self.verify_row_visible(category_name)

    async def verify_category_not_in_table(self, category_name: str):
        await self.verify_row_hidden(category_name)

    async def cancel_delete_job_category(self, category_name: str):
        await self.cancel_delete_row(category_name)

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
            await self.wait_for_table_page_ready()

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
            await self.wait_for_table_page_ready()
