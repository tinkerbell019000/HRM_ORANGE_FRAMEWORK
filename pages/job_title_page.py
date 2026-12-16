import os
import tempfile

from pages.base_page import BasePage
from utils.logger import get_logger
from utils.test_data import ApiEndpoint, AppRoute, ButtonText, JobTitleData, JobTitleField, ToastMessage, ValidationMessage

logger = get_logger(__name__)


class JobTitlePage(BasePage):
    def _init_locators(self):
        self.TEXTAREA_BY_LABEL = "div:has(> label:text-is('{}')) + div textarea"
        self.FILE_INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input[type='file']"
        self.RADIO_BY_LABEL = "label:has-text('{}') input[type='radio'] + span"

    @staticmethod
    def create_temp_spec_file(size_bytes: int = 512, suffix: str = ".txt") -> str:
        tmp = tempfile.NamedTemporaryFile(delete=False, prefix="job_spec_", suffix=suffix)
        tmp.write(b"A" * size_bytes)
        tmp.close()
        return tmp.name

    @staticmethod
    def remove_temp_file(file_path: str | None):
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

    async def navigate_to_job_titles(self):
        await self.navigate_to_route(AppRoute.JOB_TITLES)

    async def open_add_job_title_form(self):
        await self.click_button(ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, JobTitleField.JOB_TITLE)

    async def open_edit_job_title_form(self, job_title: str):
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, job_title, "last")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, job_title, JobTitleField.JOB_TITLE)

    async def enter_job_title(self, title: str):
        await self.enter_field_by_label(JobTitleField.JOB_TITLE, title)

    async def enter_textarea_field(self, field_label: str, value: str):
        await self.actions.enter_text(self.TEXTAREA_BY_LABEL, value, field_label)

    async def upload_job_specification(self, file_path: str, field_label: str = JobTitleField.JOB_SPECIFICATION):
        selector = self.FILE_INPUT_BY_LABEL if field_label else "input[type='file']"
        formatted_selector = selector.format(field_label) if field_label else selector
        await self.page.locator(formatted_selector).wait_for(state="attached")
        if field_label:
            await self.actions.file_upload(self.FILE_INPUT_BY_LABEL, file_path, field_label)
        else:
            await self.actions.file_upload("input[type='file']", file_path)

    async def select_spec_file_action(self, action_label: str):
        await self.actions.click_on_element(self.RADIO_BY_LABEL, action_label)

    async def verify_title_negative(self, invalid_title: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.verify_field_negative(JobTitleField.JOB_TITLE, invalid_title, expected_error)

    async def verify_textarea_negative(self, field_label: str, invalid_text: str, expected_error: str):
        await self.enter_textarea_field(field_label, invalid_text)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_oversized_specification_negative(self, oversized_file_path: str):
        await self.upload_job_specification(oversized_file_path)
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, JobTitleData.ERR_FILE_SIZE, JobTitleField.JOB_SPECIFICATION, exact=False)

    async def create_job_title(self, job_title: str = None, description: str = "", spec_file_path: str = None, note: str = "") -> str:
        target_title = job_title or JobTitleData.random_job_title()
        logger.info(f"Creating job title: {target_title}")
        await self.open_add_job_title_form()
        await self.enter_job_title(target_title)
        if description:
            await self.enter_textarea_field(JobTitleField.JOB_DESCRIPTION, description)
        if spec_file_path:
            await self.upload_job_specification(spec_file_path)
        if note:
            await self.enter_textarea_field(JobTitleField.NOTE, note)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobTitleField.JOB_TITLE)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.SAVED)
        await self.wait_for_table_page_ready()
        return target_title

    async def update_job_title(self, current_title: str, new_title: str = None, new_description: str = None, spec_action: str = None, new_spec_file_path: str = None, new_note: str = None) -> str:
        target_title = new_title or JobTitleData.random_job_title("UpdJob")
        logger.info(f"Updating job title '{current_title}' -> '{target_title}'")
        await self.open_edit_job_title_form(current_title)
        await self.enter_job_title(target_title)
        if new_description is not None:
            await self.enter_textarea_field(JobTitleField.JOB_DESCRIPTION, new_description)
        if spec_action:
            await self.select_spec_file_action(spec_action)
            if spec_action == JobTitleData.SPEC_ACTION_REPLACE and new_spec_file_path:
                await self.upload_job_specification(new_spec_file_path, field_label=None)
        if new_note is not None:
            await self.enter_textarea_field(JobTitleField.NOTE, new_note)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, JobTitleField.JOB_TITLE)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.UPDATED)
        await self.wait_for_table_page_ready()
        return target_title

    async def click_cancel(self):
        await super().click_cancel()
        await self.wait_for_table_page_ready()

    async def verify_job_title_in_table(self, job_title: str):
        await self.verify_row_visible(job_title)

    async def verify_job_title_not_in_table(self, job_title: str):
        await self.verify_row_hidden(job_title)

    async def verify_job_title_details(self, job_title: str, expected_description: str = None, expected_note: str = None):
        await self.open_edit_job_title_form(job_title)
        if expected_description is not None:
            await self.actions.waits.wait_for_input_populated(self.TEXTAREA_BY_LABEL, expected_description, JobTitleField.JOB_DESCRIPTION)
        if expected_note is not None:
            await self.actions.waits.wait_for_input_populated(self.TEXTAREA_BY_LABEL, expected_note, JobTitleField.NOTE)
        await self.click_cancel()

    async def cancel_delete_job_title(self, job_title: str):
        await self.cancel_delete_row(job_title)

    async def delete_job_title(self, job_title: str):
        if not job_title:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_job_titles()
        if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, job_title):
            await self.actions.click_on_element(self.ROW_ACTION_BUTTON, job_title, "first")
            await self.click_button(ButtonText.CONFIRM_DELETE)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
            await self.wait_for_table_page_ready()

    async def delete_job_titles(self, job_titles: list[str]):
        if not job_titles:
            return
        await self.delete_multiple_job_titles(job_titles)

    async def cancel_delete_multiple_job_titles(self, job_titles: list[str]):
        if not job_titles:
            return
        for title in job_titles:
            await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, title)
            await self.actions.click_on_element(self.ROW_CHECKBOX_BY_TEXT, title)
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.DELETE_SELECTED)
        await self.click_button(ButtonText.DELETE_SELECTED)
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.click_button(ButtonText.CANCEL_DELETE)
        for title in job_titles:
            await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, title)

    async def delete_multiple_job_titles(self, job_titles: list[str]):
        if not job_titles:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_job_titles()
        for title in job_titles:
            if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, title):
                await self.actions.click_on_element(self.ROW_CHECKBOX_BY_TEXT, title)
        if await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.DELETE_SELECTED):
            await self.click_button(ButtonText.CONFIRM_DELETE)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
            await self.wait_for_table_page_ready()

    async def verify_column_sorting(self, column_name: str, sort_order: str):
        await self.verify_sorted_column(column_name, sort_order, ApiEndpoint.JOB_TITLES)
