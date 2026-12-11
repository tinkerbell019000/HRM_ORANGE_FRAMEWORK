from playwright.async_api import Page
from pages.base_page import BasePage
from utils.test_data import AdminData

class AdminPage(BasePage):
    def __init__(self, page: Page):
        BasePage.__init__(self, page)
        self.DASHBOARD_HEADER = "//header//span/h6[not(preceding-sibling::h6)]"
        self.CHECKBOX_BY_LABEL = "//label[normalize-space()='{}']//input[@type='checkbox']/following-sibling::span"
        self.AUTOCOMPLETE_OPTION = "//div[@role='listbox']//div[@role='option' and not(contains(.,'Searching'))]"
        self.TABLE_CHECKBOX_BY_ROLE = "//div[@role='{}'][contains(.,'{}')]//input[@type='checkbox']/following-sibling::span"
        self.TABLE_ROW_BY_TEXT = "//div[@role='row'][.//div[normalize-space()='{}']]"
        self.ROW_ACTION_BUTTON = "//div[@role='row'][.//div[normalize-space()='{}']]//button[{}-sibling::button]"
        self.DROPDOWN_BY_LABEL = "//label[normalize-space()='{}']/parent::div/following-sibling::div//div[normalize-space() and not(.//div)]"
        self.DROPDOWN_OPTION = "//div[@role='listbox']//div[@role='option'][contains(normalize-space(),'{}')]"
        self.INPUT_BY_LABEL = "//label[normalize-space()='{}']/parent::div/following-sibling::div//input"
        self.FIELD_ERROR_BY_LABEL = "//label[normalize-space()='{}']/parent::div/following-sibling::span"
        self.COLUMN_SORT_TRIGGER = "//div[@role='columnheader'][contains(.,'{}')]//i[following-sibling::div[@role='dropdown']]"
        self.COLUMN_SORT_OPTION = "//div[@role='columnheader'][contains(.,'{}')]//ul[@role='menu']//span[normalize-space()='{}']"
        self.COLUMN_CELLS_BY_HEADER = ("//div[@role='table']//div[@role='row'][.//div[@role='cell']]" "//div[@role='cell'][count(//div[@role='columnheader'][contains(.,'{}')]/preceding-sibling::div[@role='columnheader'] " "| //div[@role='columnheader'][contains(.,'{}')])]")

    async def navigate_to_admin(self):
        if "/admin/viewSystemUsers" not in self.page.url:
            await self.click_side_menu("Admin")
            await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
            await self.wait_for_loader()
        await self.asserts.assert_text(self.DASHBOARD_HEADER, "Admin")

    async def open_add_user_form(self):
        await self.click_button("Add")
        await self.asserts.assert_visible(self.INPUT_BY_LABEL, "Username")

    async def open_edit_user_form(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "preceding")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, username, "Username")

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHECKBOX_BY_LABEL, "Yes")
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, "Password")

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
        await self.actions.click_on_element(self.DROPDOWN_OPTION, option)

    async def enter_text_field(self, label: str, value: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, value, label)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_text_field("Employee Name", partial_name)
        await self.actions.click_first_element(self.AUTOCOMPLETE_OPTION)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = AdminData.ERR_REQUIRED):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, dropdown_label)
        await self.actions.click_first_element(self.DROPDOWN_OPTION, "")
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
        await self.select_dropdown_option("User Role", role)
        await self.select_employee_name(employee_hint)
        await self.select_dropdown_option("Status", status)
        await self.enter_text_field("Username", target_username)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, "Username")
        await self.enter_text_field("Password", password)
        await self.enter_text_field("Confirm Password", password)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_SAVED)
        await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.wait_for_loader()
        return target_username

    async def update_user(self,current_username: str,new_username: str = None,new_role: str = AdminData.UPDATED_ROLE,new_status: str = AdminData.UPDATED_STATUS,new_password: str = AdminData.UPDATED_PASSWORD,) -> str:
        target_username = new_username or AdminData.random_username("upd")
        await self.open_edit_user_form(current_username)
        await self.select_dropdown_option("User Role", new_role)
        await self.select_dropdown_option("Status", new_status)
        await self.enter_text_field("Username", target_username)
        if new_password:
            await self.enable_change_password()
            await self.enter_text_field("Password", new_password)
            await self.enter_text_field("Confirm Password", new_password)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, "Username")
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_UPDATED)
        await self.asserts.assert_url("/admin/viewSystemUsers", exact=False)
        await self.wait_for_loader()
        return target_username

    async def search_user(self, username: str):
        await self.enter_text_field("Username", username)
        async with self.page.expect_response(lambda res: "/api/v2/admin/users" in res.url and res.status == 200):
            await self.click_submit()
        await self.wait_for_loader()

    async def verify_user_in_table(self, username: str):
        await self.search_user(username)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, username)

    async def cancel_delete_user(self, username: str):
        await self.search_user(username)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "following")
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, "No, Cancel")
        await self.click_button("No, Cancel")
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, username)

    async def delete_user(self, username: str):
        await self.search_user(username)
        if await self.actions.is_element_visible(self.TABLE_ROW_BY_TEXT, username):
            await self.actions.click_on_element(self.ROW_ACTION_BUTTON, username, "following")
            await self.click_button("Yes, Delete")
            await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_DELETED)
            await self.wait_for_loader()

    async def delete_users(self, usernames: list[str], batch_prefix: str = None):
        if not usernames:
            return
        await self.navigate_to_admin()
        if batch_prefix and await self._bulk_delete_by_prefix(batch_prefix):
            return
        for username in usernames:
            await self.delete_user(username)

    async def _bulk_delete_by_prefix(self, batch_prefix: str) -> bool:
        await self.search_user(batch_prefix)
        if not await self.actions.click_if_visible(self.TABLE_CHECKBOX_BY_ROLE, "columnheader", ""):
            return False
        if not await self.actions.click_if_visible(self.BUTTON_BY_TEXT, "Delete Selected"):
            return False
        await self.click_button("Yes, Delete")
        await self.asserts.assert_visible(self.TOAST_MESSAGE, AdminData.MSG_DELETED)
        await self.wait_for_loader()
        return True

    async def verify_column_sorting(self, column_name: str, sort_order: str):
        await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, column_name)
        async with self.page.expect_response(lambda res: "/api/v2/admin/users" in res.url and res.status == 200):
            await self.actions.click_on_element(self.COLUMN_SORT_OPTION, column_name, sort_order)
        await self.wait_for_loader()
        cell_values = [ text.strip() for text in await self.actions.get_all_texts(self.COLUMN_CELLS_BY_HEADER, column_name, column_name) if text.strip()]
        await self.asserts.assert_list_sorted(cell_values, sort_order, context=f"{column_name} column")
