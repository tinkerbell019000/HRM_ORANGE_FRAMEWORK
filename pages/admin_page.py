from pages.base_page import BasePage
from utils.test_data import AdminData, AdminField, ApiEndpoint, AppRoute, ButtonText, ToastMessage, ValidationMessage


class AdminPage(BasePage):
    def _init_locators(self):
        self.CHECKBOX_BY_CONTEXT = "{}:has-text('{}') input[type='checkbox'] + span"
        self.AUTOCOMPLETE_OPTION = "[role='option']:not(:has-text('Searching'))"

    async def navigate_to_admin(self):
        await self.navigate_to_route(AppRoute.ADMIN_USERS)

    async def open_add_user_form(self):
        await self.click_button(ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE)

    async def open_edit_user_form(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "last")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, username, AdminField.USERNAME)

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHECKBOX_BY_CONTEXT, "label", AdminData.LABEL_YES)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)

    async def enter_text_field(self, label: str, value: str):
        await self.enter_field_by_label(label, value)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_text_field(AdminField.EMPLOYEE_NAME, partial_name)
        await self.actions.click_first_element(self.AUTOCOMPLETE_OPTION)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, dropdown_label)
        await self.actions.click_first_element(self.DROPDOWN_OPTION, "")
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, dropdown_label, exact=False)

    async def verify_text_field_negative(self, field_label: str, invalid_value: str, expected_error: str):
        await self.verify_field_negative(field_label, invalid_value, expected_error)

    async def verify_employee_autocomplete_negative(self, invalid_name: str = AdminData.INVALID_EMPLOYEE, expected_error: str = ValidationMessage.INVALID):
        await self.verify_field_negative(AdminField.EMPLOYEE_NAME, invalid_name, expected_error)

    async def create_user(self, username: str = None, password: str = AdminData.VALID_PASSWORD, role: str = AdminData.DEFAULT_ROLE, status: str = AdminData.DEFAULT_STATUS, employee_hint: str = AdminData.EMPLOYEE_HINT) -> str:
        target_username = username or AdminData.random_username("usr")
        await self.open_add_user_form()
        await self.select_dropdown_option(AdminField.USER_ROLE, role)
        await self.select_employee_name(employee_hint)
        await self.select_dropdown_option(AdminField.STATUS, status)
        await self.enter_text_field(AdminField.USERNAME, target_username)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, AdminField.USERNAME)
        await self.enter_text_field(AdminField.PASSWORD, password)
        await self.enter_text_field(AdminField.CONFIRM_PASSWORD, password)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.SAVED)
        await self.wait_for_table_page_ready()
        return target_username

    async def update_user(self, current_username: str, new_username: str = None, new_role: str = AdminData.UPDATED_ROLE, new_status: str = AdminData.UPDATED_STATUS, new_password: str = AdminData.UPDATED_PASSWORD) -> str:
        target_username = new_username or AdminData.random_username("upd")
        await self.open_edit_user_form(current_username)
        await self.select_dropdown_option(AdminField.USER_ROLE, new_role)
        await self.select_dropdown_option(AdminField.STATUS, new_status)
        await self.enter_text_field(AdminField.USERNAME, target_username)
        if new_password:
            await self.enable_change_password()
            await self.enter_text_field(AdminField.PASSWORD, new_password)
            await self.enter_text_field(AdminField.CONFIRM_PASSWORD, new_password)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, AdminField.USERNAME)
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, ApiEndpoint.ADMIN_USERS, method="PUT")
        await self.wait_for_table_page_ready()
        return target_username

    async def search_user(self, username: str):
        await self.enter_text_field(AdminField.USERNAME, username)
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, ApiEndpoint.ADMIN_USERS, method="GET")
        await self.wait_for_loader()

    async def verify_user_in_table(self, username: str):
        await self.search_user(username)
        await self.verify_row_visible(username)

    async def cancel_delete_user(self, username: str):
        await self.search_user(username)
        await self.cancel_delete_row(username)

    async def delete_user(self, username: str):
        if not username:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_admin()
        await self.search_user(username)
        await self.delete_row(username)

    async def cleanup_users(self, usernames: list[str]):
        await self.api_delete_by_values(ApiEndpoint.ADMIN_USERS, "userName", usernames)

    async def verify_column_sorting(self, column_name: str, sort_order: str):
        await self.verify_sorted_column(column_name, sort_order, ApiEndpoint.ADMIN_USERS)
