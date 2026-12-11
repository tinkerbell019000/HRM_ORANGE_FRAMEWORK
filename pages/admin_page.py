from pages.base_page import BasePage
from utils.test_data import (AdminData,AdminField,ApiEndpoint,AppRoute,ButtonText,ToastMessage,ValidationMessage,)

class AdminPage(BasePage):
    def _init_locators(self):
        self.CHECKBOX_BY_CONTEXT = "{}:has-text('{}') input[type='checkbox'] + span"
        self.AUTOCOMPLETE_OPTION = "[role='option']:not(:has-text('Searching'))"
        self.TABLE_ROW_BY_TEXT = "[role='row']:has-text('{}')"
        self.ROW_ACTION_BUTTON = "[role='row']:has-text('{}') button:{}-of-type"
        self.DROPDOWN_BY_LABEL = "div:has(> label:text-is('{}')) + div > div"
        self.DROPDOWN_OPTION = "[role='option']:has-text('{}')"
        self.INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input"
        self.FIELD_ERROR_BY_LABEL = "div:has(> label:text-is('{}')) ~ span"
        self.COLUMN_SORT_TRIGGER = "[role='columnheader']:has-text('{}') i:not(ul i)"
        self.COLUMN_SORT_OPTION = "[role='columnheader']:has-text('{}') span:text-is('{}')"

    async def _wait_for_users_page_ready(self):
        await self.wait_for_page_ready(self.DASHBOARD_HEADER)
        await self.asserts.assert_text(self.DASHBOARD_HEADER, AdminData.HEADER_ADMIN)
        await self.wait_for_loader()
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.USERNAME)
        await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)

    async def navigate_to_admin(self):
        if AppRoute.ADMIN_USERS not in self.page.url:
            await self.click_side_menu(AdminData.MENU_ADMIN)
            await self.asserts.assert_url(AppRoute.ADMIN_USERS, exact=False)
        await self._wait_for_users_page_ready()

    async def open_add_user_form(self):
        await self.click_button(ButtonText.ADD)
        await self.wait_for_page_ready(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)
        await self.actions.waits.wait_for_element_visible(self.SUBMIT_BUTTON)

    async def open_edit_user_form(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "last")
        await self.wait_for_page_ready(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, username, AdminField.USERNAME)
        await self.actions.waits.wait_for_element_visible(self.SUBMIT_BUTTON)

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHECKBOX_BY_CONTEXT, "label", AdminData.LABEL_YES)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
        await self.actions.click_on_element(self.DROPDOWN_OPTION, option)

    async def enter_text_field(self, label: str, value: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, value, label)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_text_field(AdminField.EMPLOYEE_NAME, partial_name)
        await self.actions.click_first_element(self.AUTOCOMPLETE_OPTION)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, dropdown_label)
        await self.actions.click_first_element(self.DROPDOWN_OPTION, "")
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, dropdown_label, exact=False)

    async def verify_text_field_negative(self, field_label: str, invalid_value: str, expected_error: str):
        await self.enter_text_field(field_label, invalid_value)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_employee_autocomplete_negative(self, invalid_name: str = AdminData.INVALID_EMPLOYEE, expected_error: str = ValidationMessage.INVALID):
        await self.enter_text_field(AdminField.EMPLOYEE_NAME, invalid_name)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, AdminField.EMPLOYEE_NAME, exact=False)

    async def create_user(self,username: str = None,password: str = AdminData.VALID_PASSWORD,role: str = AdminData.DEFAULT_ROLE,status: str = AdminData.DEFAULT_STATUS,employee_hint: str = AdminData.EMPLOYEE_HINT,) -> str:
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
        await self.asserts.assert_url(AppRoute.ADMIN_USERS, exact=False)
        await self._wait_for_users_page_ready()
        return target_username

    async def update_user(self,current_username: str,new_username: str = None,new_role: str = AdminData.UPDATED_ROLE,new_status: str = AdminData.UPDATED_STATUS,new_password: str = AdminData.UPDATED_PASSWORD,) -> str:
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
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.UPDATED)
        await self.asserts.assert_url(AppRoute.ADMIN_USERS, exact=False)
        await self._wait_for_users_page_ready()
        return target_username

    async def search_user(self, username: str):
        await self.enter_text_field(AdminField.USERNAME, username)
        async with self.page.expect_response(lambda res: ApiEndpoint.ADMIN_USERS in res.url and res.status == 200):
            await self.click_submit()
        await self.wait_for_loader()

    async def verify_user_in_table(self, username: str):
        await self.search_user(username)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, username)

    async def cancel_delete_user(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "first")
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.click_button(ButtonText.CANCEL_DELETE)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, username)

    async def delete_user(self, username: str):
        if not username:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_admin()
        await self.search_user(username)
        if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, username):
            await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "first")
            await self.click_button(ButtonText.CONFIRM_DELETE)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
            await self._wait_for_users_page_ready()

    async def delete_users(self, usernames: list[str], batch_prefix: str = None):
        if not usernames:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_admin()
        if batch_prefix and await self._bulk_delete_by_prefix(batch_prefix):
            return
        for username in usernames:
            await self.delete_user(username)


    async def _bulk_delete_by_prefix(self, batch_prefix: str) -> bool:
        await self.search_user(batch_prefix)
        if not await self.actions.click_if_visible(self.CHECKBOX_BY_CONTEXT, "[role='columnheader']", ""):
            return False
        if not await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.DELETE_SELECTED):
            return False
        await self.click_button(ButtonText.CONFIRM_DELETE)
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
        await self._wait_for_users_page_ready()
        return True

    async def verify_column_sorting(self, column_name: str, sort_order: str):
        await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, column_name)
        async with self.page.expect_response(lambda res: ApiEndpoint.ADMIN_USERS in res.url and res.status == 200):
            await self.actions.click_on_element(self.COLUMN_SORT_OPTION, column_name, sort_order)
        await self.wait_for_loader()
        cell_values = await self.get_column_cells(column_name)
        await self.asserts.assert_list_sorted(cell_values, sort_order, context=f"{column_name} column")
