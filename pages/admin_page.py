from pages.base_page import BasePage
from utils.test_data import AdminData, AdminField, ApiEndpoint, AppRoute, ControlType, ManagedRecord, SortOrder, ToastMessage, ValidationMessage


class AdminPage(BasePage):
    _cached_emp_number: int | None = None

    async def open_add_user_form(self):
        await self.open_add_record(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE)

    async def _enable_change_password(self):
        await self.actions.waits.wait_for_element_visible(self.CHECKBOX_BY_LABEL, AdminData.LABEL_YES)
        await self.set_control(ControlType.CHECKBOX, AdminData.LABEL_YES)
        if not await self.actions.is_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD):
            await self.set_control(ControlType.CHECKBOX, AdminData.LABEL_YES)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)

    async def verify_user_form_negative(self, control_type: str, field_label: str, invalid_value: str | None = None, expected_error: str = ValidationMessage.REQUIRED, username: str | None = None, enable_toggle: bool = False):
        async def _prep():
            if enable_toggle:
                await self._enable_change_password()
            if field_label == AdminField.CONFIRM_PASSWORD:
                await self.set_control(ControlType.TEXT, AdminField.PASSWORD, AdminData.VALID_PASSWORD)

        await super().verify_form_negative(AppRoute.ADMIN_USERS, self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE, control_type, field_label, invalid_value, expected_error, edit_value=username, edit_label=AdminField.USERNAME, pre_action=self.search_user, before_submit=_prep)

    def _build_user_controls(self, username: str, role: str, status: str, employee_hint: str | None = None) -> list[tuple[str, str, str | None]]:
        controls = [(ControlType.DROPDOWN, AdminField.USER_ROLE, role)]
        if employee_hint:
            controls.append((ControlType.AUTOCOMPLETE, AdminField.EMPLOYEE_NAME, employee_hint))
        controls.extend([(ControlType.DROPDOWN, AdminField.STATUS, status), (ControlType.TEXT, AdminField.USERNAME, username)])
        return controls

    async def _fill_passwords_and_wait_username(self, password: str | None, enable_toggle: bool = False):
        if password:
            if enable_toggle:
                await self._enable_change_password()
            await self.fill_controls([(ControlType.TEXT, AdminField.PASSWORD, password), (ControlType.TEXT, AdminField.CONFIRM_PASSWORD, password)])
            await (await self.actions.find_locator(self.INPUT_BY_LABEL, AdminField.CONFIRM_PASSWORD)).press("Tab")
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, AdminField.USERNAME)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, AdminField.CONFIRM_PASSWORD)

    async def create_user(self, username: str | None = None, password: str = AdminData.VALID_PASSWORD, role: str = AdminData.DEFAULT_ROLE, status: str = AdminData.DEFAULT_STATUS, employee_hint: str = AdminData.EMPLOYEE_HINT) -> str:
        target_username = await AdminData.resolve_username("usr", username)
        controls = self._build_user_controls(target_username, role, status, employee_hint)
        await self.create_record(self.DROPDOWN_BY_LABEL, AdminField.USER_ROLE, controls, post_fill=lambda: self._fill_passwords_and_wait_username(password))
        return target_username

    async def fill_user_form(self, username: str, role: str, status: str, password: str | None = None, employee_hint: str | None = None):
        await self.fill_controls(self._build_user_controls(username, role, status, employee_hint))
        await self._fill_passwords_and_wait_username(password, enable_toggle=not employee_hint)

    async def create_user_record_via_api(self, username: str | None = None, password: str = AdminData.VALID_PASSWORD, role_id: int = 2, status: bool = True) -> ManagedRecord:
        if self._cached_emp_number is None:
            emp_res = await self.api_request("get", f"{ApiEndpoint.PIM_EMPLOYEES}?limit=1")
            first_emp, *_ = (await emp_res.json())["data"]
            self._cached_emp_number = first_emp["empNumber"]
        target_username = await AdminData.resolve_username("usr", username)
        payload = {"username": target_username, "password": password, "status": status, "userRoleId": role_id, "empNumber": self._cached_emp_number}
        return await self.create_record_via_api(ApiEndpoint.ADMIN_USERS, payload, target_username)

    async def edit_and_verify_user(self, target: ManagedRecord, new_username: str | None = None, new_role: str = AdminData.UPDATED_ROLE, new_status: str = AdminData.UPDATED_STATUS, new_password: str = AdminData.UPDATED_PASSWORD) -> str:
        updated_username = await AdminData.resolve_username("upd", new_username)
        controls = self._build_user_controls(updated_username, new_role, new_status)
        return await self.edit_and_verify_record(target, updated_username, AdminField.USERNAME, ApiEndpoint.ADMIN_USERS, controls, pre_action=self.search_user, post_fill=lambda: self._fill_passwords_and_wait_username(new_password, enable_toggle=True))

    async def search_user(self, username: str):
        await self.navigate_to_route(AppRoute.ADMIN_USERS)
        await self.apply_table_filter(f"username={username}", [(ControlType.TEXT, AdminField.USERNAME, username)])

    async def verify_no_records_for_filters(self, filters: list[tuple[str, str, str | None]]):
        await self.apply_table_filter(ApiEndpoint.ADMIN_USERS, filters)
        await self.verify_toast(ToastMessage.NO_RECORDS)

    async def verify_reset_clears_search(self, username: str):
        await self.search_user(username)
        await self.apply_table_filter(ApiEndpoint.ADMIN_USERS)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, "", AdminField.USERNAME)

    async def delete_users(self, first_user: ManagedRecord, *remaining_users: ManagedRecord):
        if remaining_users:
            await self.reload_route(AppRoute.ADMIN_USERS)
            await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, AdminField.USERNAME)
            await self.actions.click_and_wait_for_api(self.COLUMN_SORT_OPTION, ApiEndpoint.ADMIN_USERS, AdminField.USERNAME, SortOrder.DESCENDING, method="GET")
            await self.wait_for_loader()
            await self.delete_from_table(first_user.name, *(user.name for user in remaining_users))
        else:
            await self.search_user(first_user.name)
            await self.delete_from_table(first_user.name)
        for user in (first_user, *remaining_users):
            await user.clear()
