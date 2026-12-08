from pages.base_page import BasePage
from utils.test_data import AdminData


class AdminPage(BasePage):

    ADMIN_MENU = "//span[text()='Admin']"
    PAGE_HEADER = "h6.oxd-topbar-header-breadcrumb-module"
    ADD_BUTTON = "//button[normalize-space()='Add']"
    SUBMIT_BUTTON = "button[type='submit']"
    CANCEL_BUTTON = "//button[normalize-space()='Cancel']"
    CONFIRM_DELETE_BUTTON = "//button[normalize-space()='Yes, Delete']"
    CANCEL_DELETE_BUTTON = "//button[normalize-space()='No, Cancel']"
    CHANGE_PASSWORD_CHECKBOX = "//label[normalize-space()='Yes']//span"
    TOAST_MESSAGE = ".oxd-text--toast-message"
    RECORDS_FOUND_TEXT = "//span[contains(.,'Records Found') or contains(.,'No Records Found')]"
    AUTOCOMPLETE_OPTION = "//div[@role='listbox']//div[@role='option' and not(contains(.,'Searching'))]"


    DROPDOWN_BY_LABEL = "//label[text()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//div[contains(@class,'oxd-select-text-input')]"
    DROPDOWN_OPTION = "//div[@role='listbox']//div[@role='option' and normalize-space()='{}']"
    INPUT_BY_LABEL = "//label[text()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//input"
    FIELD_ERROR_BY_LABEL = "//label[text()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//span[contains(@class,'oxd-input-field-error-message')]"
    TABLE_USER_ROW = "//div[@role='row'][.//div[text()='{}']]"
    ROW_ACTION_BY_USER = "//div[@role='row'][.//div[text()='{}']]//i[contains(@class,'{}')]"

    RESET_BUTTON = "//button[normalize-space()='Reset']"
    COLUMN_SORT_ICON = "//div[@role='columnheader'][contains(.,'{}')]//i[contains(@class,'oxd-table-header-sort-icon')]"
    COLUMN_SORT_OPTION = "//div[@role='columnheader'][contains(.,'{}')]//span[normalize-space()='{}']"
    COLUMN_CELLS_BY_HEADER = (
        "//div[@class='oxd-table-body']//div[@role='row']"
        "//div[@role='cell'][count(//div[@role='columnheader'][contains(.,'{}')]/preceding-sibling::div[@role='columnheader']) + 1]"
    )


    def _locator(self, template: str, *args) -> str:
        return template.format(*args)

    async def navigate_to_admin(self):
        await self.actions.click_on_element(self.ADMIN_MENU)
        await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.asserts.assert_text(self.PAGE_HEADER, "Admin")

    async def open_add_user_form(self):
        await self.actions.click_on_element(self.ADD_BUTTON)

    async def open_edit_user_form(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_USER, username, "bi-pencil-fill"))

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self._locator(self.DROPDOWN_BY_LABEL, label))
        await self.actions.click_on_element(self._locator(self.DROPDOWN_OPTION, option))

    async def enter_text_field(self, label: str, value: str):
        await self.actions.enter_text(self._locator(self.INPUT_BY_LABEL, label), value)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_text_field("Employee Name", partial_name)
        await self.actions.click_first_element(self.AUTOCOMPLETE_OPTION)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.actions.click_on_element(self.CANCEL_BUTTON)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = "Required"):
        await self.select_dropdown_option(dropdown_label, "-- Select --")
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, dropdown_label, exact=False)

    async def verify_text_field_negative(self, field_label: str, invalid_value: str, expected_error: str):
        await self.enter_text_field(field_label, invalid_value)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_employee_autocomplete_negative(self, invalid_name: str = AdminData.INVALID_EMPLOYEE, expected_error: str = "Invalid"):
        await self.enter_text_field("Employee Name", invalid_name)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, "Employee Name", exact=False)


    async def create_user(
        self,
        username: str = None,
        password: str = AdminData.VALID_PASSWORD,
        role: str = AdminData.DEFAULT_ROLE,
        status: str = AdminData.DEFAULT_STATUS,
        employee_hint: str = AdminData.EMPLOYEE_HINT,
    ) -> str:
        target_username = username or AdminData.random_username("usr")
        await self.open_add_user_form()
        await self.select_dropdown_option("User Role", role)
        await self.select_employee_name(employee_hint)
        await self.select_dropdown_option("Status", status)
        await self.enter_text_field("Username", target_username)
        await self.enter_text_field("Password", password)
        await self.enter_text_field("Confirm Password", password)
        await self.actions.waits.wait_for_network_idle()
        await self.click_submit()
        await self.asserts.assert_text(self.TOAST_MESSAGE, "Successfully Saved", exact=False)
        await self.verify_user_in_table(target_username)
        return target_username

    async def update_user(self,current_username: str,new_username: str = None,
        new_role: str = AdminData.UPDATED_ROLE,
        new_status: str = AdminData.UPDATED_STATUS,
        new_password: str = AdminData.UPDATED_PASSWORD,
    ) -> str:
        target_username = new_username or AdminData.random_username("upd")
        await self.open_edit_user_form(current_username)
        await self.select_dropdown_option("User Role", new_role)
        await self.select_dropdown_option("Status", new_status)
        await self.enter_text_field("Username", target_username)
        if new_password:
            await self.actions.click_on_element(self.CHANGE_PASSWORD_CHECKBOX)
            await self.enter_text_field("Password", new_password)
            await self.enter_text_field("Confirm Password", new_password)
        await self.actions.waits.wait_for_network_idle()
        await self.click_submit()
        await self.asserts.assert_text(self.TOAST_MESSAGE, "Successfully Updated", exact=False)
        await self.verify_user_in_table(target_username)
        return target_username

    async def search_user(self, username: str):
        await self.enter_text_field("Username", username)
        await self.click_submit()

    async def verify_user_in_table(self, username: str):
        await self.search_user(username)
        await self.asserts.assert_visible(self.TABLE_USER_ROW, username)

    async def cancel_delete_user(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_USER, username, "bi-trash"))
        await self.asserts.assert_visible(self.CANCEL_DELETE_BUTTON)
        await self.actions.click_on_element(self.CANCEL_DELETE_BUTTON)
        await self.asserts.assert_visible(self.TABLE_USER_ROW, username)

    async def delete_user(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_USER, username, "bi-trash"))
        await self.actions.click_on_element(self.CONFIRM_DELETE_BUTTON)
        await self.asserts.assert_text(self.TOAST_MESSAGE, "Successfully Deleted", exact=False)
        await self.search_user(username)
        await self.asserts.assert_text(self.RECORDS_FOUND_TEXT, "No Records Found", exact=False)

    async def reset_search(self):
        await self.actions.click_on_element(self.RESET_BUTTON)

    async def sort_column(self, column_name: str, order: str):
        await self.actions.click_on_element(self._locator(self.COLUMN_SORT_ICON, column_name))
        await self.actions.click_on_element(self._locator(self.COLUMN_SORT_OPTION, column_name, order))

    async def get_column_values(self, column_name: str) -> list[str]:
        values = await self.actions.get_all_texts(self._locator(self.COLUMN_CELLS_BY_HEADER, column_name))
        return [val.strip() for val in values if val.strip()]

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHANGE_PASSWORD_CHECKBOX)

    async def verify_column_sorting(self, column_name: str, order: str):
        await self.sort_column(column_name, order)
        actual_values = await self.get_column_values(column_name)
        await self.asserts.assert_list_sorted(actual_values, order, context=f"{column_name} column")


    async def delete_users(self, usernames: list[str]):
        for username in usernames:
            await self.navigate_to_admin()
            await self.delete_user(username)
