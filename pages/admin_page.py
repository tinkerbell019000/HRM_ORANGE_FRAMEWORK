from pages.base_page import BasePage
from pages.dashboard_page import DashboardPage
from utils.test_data import AdminData


class AdminPage(BasePage):
    CHANGE_PASSWORD_CHECKBOX = "//label[normalize-space()='Yes']//span"
    AUTOCOMPLETE_OPTION = "//div[@role='listbox']//div[@role='option' and not(contains(.,'Searching'))]"
    ROW_CHECKBOX_BY_USER = "//div[@role='row'][.//div[normalize-space()='{}']]//span[contains(@class,'oxd-checkbox-input')]"
    SELECT_ALL_CHECKBOX = "//div[@role='columnheader']//span[contains(@class,'oxd-checkbox-input')]"
    TABLE_USER_ROW = "//div[@role='row'][.//div[normalize-space()='{}']]"
    ROW_ACTION_BY_USER = "//div[@role='row'][.//div[normalize-space()='{}']]//i[contains(@class,'{}')]"
    DROPDOWN_BY_LABEL = "//label[normalize-space()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//div[contains(@class,'oxd-select-text-input')]"
    DROPDOWN_OPTION = "//div[@role='listbox']//div[@role='option' and normalize-space()='{}']"
    INPUT_BY_LABEL = "//label[normalize-space()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//input"
    FIELD_ERROR_BY_LABEL = "//label[normalize-space()='{}']/ancestor::div[contains(@class,'oxd-input-group')]//span[contains(@class,'oxd-input-field-error-message')]"
    COLUMN_SORT_ICON = "//div[@role='columnheader'][contains(.,'{}')]//i[contains(@class,'oxd-table-header-sort-icon')]"
    COLUMN_SORT_OPTION = "//div[@role='columnheader'][contains(.,'{}')]//span[normalize-space()='{}']"
    COLUMN_CELLS_BY_HEADER = ("//div[@class='oxd-table-body']//div[@role='row']""//div[@role='cell'][count(//div[@role='columnheader'][contains(.,'{}')]/preceding-sibling::div[@role='columnheader']) + 1]")

    def __init__(self, page):
        super().__init__(page)
        self.dashboard = DashboardPage(page)

    async def navigate_to_admin(self):
        await self.dashboard.navigate_to_admin()
        await self.wait_for_loader()

    async def open_add_user_form(self):
        await self.actions.click_on_element(self.ADD_BUTTON)
        await self.wait_for_loader()

    async def open_edit_user_form(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self._locator(self.ROW_ACTION_BY_USER, username, "bi-pencil-fill"))
        await self.wait_for_loader()
        await self.actions.waits.wait_for_input_populated(self._locator(self.INPUT_BY_LABEL, "Username"), username)

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHANGE_PASSWORD_CHECKBOX)

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
        await self.actions.click_on_element(self.DROPDOWN_OPTION, option)

    async def enter_text_field(self, label: str, value: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, value, label)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_text_field(AdminField.EMPLOYEE_NAME, partial_name)
        await self.actions.click_first_element(self.AUTOCOMPLETE_OPTION)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = AdminData.ERR_REQUIRED):
        await self.select_dropdown_option(dropdown_label, "-- Select --")
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, dropdown_label, exact=False)

    async def verify_text_field_negative(self, field_label: str, invalid_value: str, expected_error: str):
        await self.enter_text_field(field_label, invalid_value)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_employee_autocomplete_negative(self, invalid_name: str = AdminData.INVALID_EMPLOYEE, expected_error: str = AdminData.ERR_INVALID):
        await self.enter_text_field("Employee Name", invalid_name)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, "Employee Name", exact=False)

    async def create_user(self,username: str = None,password: str = AdminData.VALID_PASSWORD,role: str = AdminData.DEFAULT_ROLE,status: str = AdminData.DEFAULT_STATUS,employee_hint: str = AdminData.EMPLOYEE_HINT,) -> str:
        target_username = username or AdminData.random_username("usr")
        await self.open_add_user_form()
        await self.select_dropdown_option(AdminField.USER_ROLE, role)
        await self.select_employee_name(employee_hint)
        await self.select_dropdown_option("Status", status)
        await self.enter_text_field("Username", target_username)
        await self.actions.waits.wait_for_element_hidden(self._locator(self.FIELD_ERROR_BY_LABEL, "Username"))
        await self.enter_text_field("Password", password)
        await self.enter_text_field("Confirm Password", password)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_SAVED)
        await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.wait_for_loader()
        return target_username

    async def update_user(
        self,current_username: str,new_username: str = None,new_role: str = AdminData.UPDATED_ROLE,new_status: str = AdminData.UPDATED_STATUS,new_password: str = AdminData.UPDATED_PASSWORD,) -> str:
        target_username = new_username or AdminData.random_username("upd")
        await self.open_edit_user_form(current_username)
        await self.select_dropdown_option(AdminField.USER_ROLE, new_role)
        await self.select_dropdown_option(AdminField.STATUS, new_status)
        await self.enter_text_field(AdminField.USERNAME, target_username)
        if new_password:
            await self.enable_change_password()
            await self.enter_text_field("Password", new_password)
            await self.enter_text_field("Confirm Password", new_password)
        await self.actions.waits.wait_for_element_hidden(self._locator(self.FIELD_ERROR_BY_LABEL, "Username"))
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_UPDATED)
        await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.wait_for_loader()
        return target_username

    async def search_user(self, username: str):
        await self.enter_text_field("Username", username)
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
        row_trash = self.actions.find_locator(self._locator(self.ROW_ACTION_BY_USER, username, "bi-trash"))
        if await row_trash.is_visible():
            await row_trash.click()
            await self.actions.click_on_element(self.CONFIRM_DELETE_BUTTON)
            await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_DELETED)
            await self.wait_for_loader()

    async def delete_users(self, usernames: list[str], batch_prefix: str = None):
        if not usernames:
            return
        await self.navigate_to_admin()
        if batch_prefix:
            await self.search_user(batch_prefix)
            select_all = self.actions.find_locator(self.SELECT_ALL_CHECKBOX)
            if await select_all.is_visible():
                await select_all.click()
                delete_selected = self.actions.find_locator(self.DELETE_SELECTED_BUTTON)
                if await delete_selected.is_visible():
                    await delete_selected.click()
                    await self.actions.click_on_element(self.CONFIRM_DELETE_BUTTON)
                    await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_DELETED)
                    await self.wait_for_loader()
                    return
        for username in usernames:
            await self.delete_user(username)

    async def verify_column_sorting(self, column_name: str, sort_order: str):
        await self.actions.click_on_element(self._locator(self.COLUMN_SORT_ICON, column_name))
        await self.actions.click_on_element(self._locator(self.COLUMN_SORT_OPTION, column_name, sort_order))
        await self.wait_for_loader()
        cell_values = [text.strip() for text in await self.actions.get_all_texts(self._locator(self.COLUMN_CELLS_BY_HEADER, column_name)) if text.strip()]
        await self.asserts.assert_list_sorted(cell_values, sort_order, context=f"{column_name} column")
