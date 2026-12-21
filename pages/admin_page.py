from config.config import Config
from pages.base_page import BasePage
from utils.test_data import AdminData, AdminField, ApiEndpoint, ButtonText, ManagedRecord, ToastMessage, ValidationMessage


class AdminPage(BasePage):
    CHECKBOX_BY_LABEL = "label:has-text('{}') input[type='checkbox'] + span"
    AUTOCOMPLETE_OPTION = "[role='listbox'] > [role='option']:not(:has-text('Searching')):not([role='option'] + [role='option'])"

    async def open_add_user_form(self):
        await self.click_button(ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE)

    async def enable_change_password(self):
        await self.actions.click_on_element(self.CHECKBOX_BY_LABEL, AdminData.LABEL_YES)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)

    async def prepare_password_validation(self, field_label: str, enable_toggle: bool = False):
        if enable_toggle:
            await self.enable_change_password()
        if field_label == AdminField.CONFIRM_PASSWORD:
            await self.enter_field_by_label(AdminField.PASSWORD, AdminData.VALID_PASSWORD)

    async def select_employee_name(self, partial_name: str = AdminData.EMPLOYEE_HINT):
        await self.enter_field_by_label(AdminField.EMPLOYEE_NAME, partial_name)
        await self.actions.waits.wait_for_element_visible(self.AUTOCOMPLETE_OPTION)
        await self.actions.click_on_element(self.AUTOCOMPLETE_OPTION)

    async def verify_user_form_negative(self, field_label: str, invalid_value: str | None = None, expected_error: str = ValidationMessage.REQUIRED, username: str | None = None, enable_toggle: bool = False):
        await (self.open_edit_record(username, AdminField.USERNAME, pre_action=self.search_user) if username else self.open_add_user_form())
        try:
            if field_label in AdminData.DROPDOWN_REQUIRED_CASES:
                await self.verify_dropdown_negative(field_label, expected_error)
            else:
                await self.prepare_password_validation(field_label, enable_toggle=enable_toggle)
                await self.verify_field_negative(field_label, invalid_value, expected_error)
        finally:
            await self.click_cancel()

    async def fill_user_form(self, username: str, role: str, status: str, password: str | None = None, employee_hint: str | None = None):
        await self.select_dropdown_option(AdminField.USER_ROLE, role)
        if employee_hint:
            await self.select_employee_name(employee_hint)
        await self.select_dropdown_option(AdminField.STATUS, status)
        await self.enter_field_by_label(AdminField.USERNAME, username)
        if password:
            if not employee_hint:
                await self.enable_change_password()
            for field in (AdminField.PASSWORD, AdminField.CONFIRM_PASSWORD):
                await self.enter_field_by_label(field, password)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, AdminField.USERNAME)

    async def create_user_via_api(self, username: str | None = None, password: str = AdminData.VALID_PASSWORD, role_id: int = 2, status: bool = True) -> str:
        target_username = AdminData.resolve_username("usr", username)
        emp_res = await self.page.request.get(Config.url(f"{ApiEndpoint.PIM_EMPLOYEES}?limit=1"))
        emp_number = (await emp_res.json())["data"][0]["empNumber"]
        await self.page.request.post(Config.url(ApiEndpoint.ADMIN_USERS), data={"username": target_username, "password": password, "status": status, "userRoleId": role_id, "empNumber": emp_number})
        return target_username

    async def create_user(self, username: str | None = None, password: str = AdminData.VALID_PASSWORD, role: str = AdminData.DEFAULT_ROLE, status: str = AdminData.DEFAULT_STATUS, employee_hint: str = AdminData.EMPLOYEE_HINT) -> str:
        target_username = AdminData.resolve_username("usr", username)
        await self.open_add_user_form()
        await self.fill_user_form(target_username, role, status, password=password, employee_hint=employee_hint)
        await self.click_submit()
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.SAVED)
        await self.wait_for_loader()
        return target_username

    async def update_user(self, target: ManagedRecord, new_username: str | None = None, new_role: str = AdminData.UPDATED_ROLE, new_status: str = AdminData.UPDATED_STATUS, new_password: str = AdminData.UPDATED_PASSWORD) -> str:
        target_username = AdminData.resolve_username("upd", new_username)
        await self.open_edit_record(target.name, AdminField.USERNAME, pre_action=self.search_user)
        await self.fill_user_form(target_username, new_role, new_status, password=new_password)
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, ApiEndpoint.ADMIN_USERS, method="PUT")
        await self.wait_for_loader()
        return target.rename(target_username)

    async def edit_and_verify_user(self, target: ManagedRecord, **update_kwargs) -> str:
        updated_username = await self.update_user(target, **update_kwargs)
        await self.verify_row_visible(updated_username, pre_action=self.search_user)
        return updated_username

    async def search_user(self, username: str):
        await self.enter_field_by_label(AdminField.USERNAME, username)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, username, AdminField.USERNAME)
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, f"username={username}", method="GET")
        await self.wait_for_loader()

    async def delete_users(self, *users: ManagedRecord):
        for user in users:
            await self.search_user(user.name)
            await self.delete_from_table(user.name)
            user.clear()
