import asyncio

import pytest

from pages.admin_page import AdminPage
from pages.login_page import LoginPage
from utils.test_data import AdminData, AdminField, ApiEndpoint, AppRoute, ButtonText, ControlType, HttpStatus, ManagedRecord, ValidationMessage


@pytest.fixture(autouse=True)
async def ensure_admin_ready(login_page: LoginPage, admin_page: AdminPage):
    if AppRoute.LOGIN in admin_page.page.url:
        await login_page.ensure_logged_in()
    if AppRoute.ADMIN_USERS in admin_page.page.url:
        current_search = await admin_page.actions.find_locator(admin_page.INPUT_BY_LABEL, AdminField.USERNAME).input_value() if await admin_page.actions.is_element_visible(admin_page.INPUT_BY_LABEL, AdminField.USERNAME) else ""
        if current_search:
            await admin_page.apply_table_filter(ApiEndpoint.ADMIN_USERS)
            return
    await admin_page.navigate_to_route(AppRoute.ADMIN_USERS)


@pytest.fixture(scope="module")
async def reusable_user(login_page: LoginPage, admin_page: AdminPage):
    record = ManagedRecord()
    try:
        if AppRoute.LOGIN in admin_page.page.url:
            await login_page.ensure_logged_in()
        record = await admin_page.create_user_record_via_api()
        yield record
    finally:
        await admin_page.delete_by_ids(ApiEndpoint.ADMIN_USERS, record.record_id)


@pytest.fixture
async def managed_user(admin_page: AdminPage):
    record = ManagedRecord()
    try:
        record = await admin_page.create_user_record_via_api()
        yield record
    finally:
        await admin_page.delete_by_ids(ApiEndpoint.ADMIN_USERS, record.record_id)


@pytest.fixture
async def managed_users(admin_page: AdminPage):
    records: list[ManagedRecord] = []
    try:
        records = list(await asyncio.gather(*(admin_page.create_user_record_via_api(username=u_name) for u_name in await AdminData.sorting_usernames())))
        yield [r_name.name for r_name in records]
    finally:
        await admin_page.delete_by_ids(ApiEndpoint.ADMIN_USERS, *(r_name.record_id for r_name in records))


@pytest.fixture
async def bulk_managed_users(admin_page: AdminPage):
    records: list[ManagedRecord] = []
    try:
        records = list(await asyncio.gather(*(admin_page.create_user_record_via_api(username=u_name) for u_name in await AdminData.bulk_usernames())))
        yield records
    finally:
        await admin_page.delete_by_ids(ApiEndpoint.ADMIN_USERS, *(r_name.record_id for r_name in records))


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_add_user_dropdown_required_validation(admin_page: AdminPage, dropdown_label: str):
    await admin_page.verify_user_form_negative(ControlType.DROPDOWN, dropdown_label)


@pytest.mark.parametrize("field_label, invalid_value, expected_error", AdminData.ADD_TEXT_VALIDATION_CASES)
async def test_add_user_text_field_validation(admin_page: AdminPage, field_label: str, invalid_value: str, expected_error: str):
    await admin_page.verify_user_form_negative(ControlType.TEXT, field_label, invalid_value, expected_error)


async def test_add_user_duplicate_username_validation(admin_page: AdminPage, reusable_user: ManagedRecord):
    await admin_page.verify_user_form_negative(ControlType.TEXT, AdminField.USERNAME, reusable_user.name, ValidationMessage.ALREADY_EXISTS)


async def test_add_user_invalid_employee_name_validation(admin_page: AdminPage):
    await admin_page.verify_user_form_negative(ControlType.TEXT, AdminField.EMPLOYEE_NAME, AdminData.INVALID_EMPLOYEE, ValidationMessage.INVALID)


async def test_add_user_success(admin_page: AdminPage):
    created_username = None
    try:
        created_username = await admin_page.create_user()
        await admin_page.verify_row_state(created_username, pre_action=admin_page.search_user)
    finally:
        await admin_page.delete_via_api(ApiEndpoint.ADMIN_USERS, "userName", created_username)


async def test_cancel_add_user_does_not_create_user(admin_page: AdminPage):
    candidate = await AdminData.resolve_username()
    await admin_page.open_add_user_form()
    await admin_page.verify_heading(AdminData.ADD_HEADING)
    await admin_page.fill_user_form(candidate, AdminData.DEFAULT_ROLE, AdminData.DEFAULT_STATUS, password=AdminData.VALID_PASSWORD, employee_hint=AdminData.EMPLOYEE_HINT)
    await admin_page.click_button(ButtonText.CANCEL)
    try:
        await admin_page.verify_no_records_for_filters([(ControlType.TEXT, AdminField.USERNAME, candidate)])
    finally:
        await admin_page.apply_table_filter(ApiEndpoint.ADMIN_USERS)


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_edit_user_dropdown_required_validation(admin_page: AdminPage, reusable_user: ManagedRecord, dropdown_label: str):
    await admin_page.verify_user_form_negative(ControlType.DROPDOWN, dropdown_label, username=reusable_user.name)


@pytest.mark.parametrize("field_label, invalid_value, expected_error, requires_password_toggle", AdminData.EDIT_TEXT_VALIDATION_CASES)
async def test_edit_user_text_field_validation(admin_page: AdminPage, reusable_user: ManagedRecord, field_label: str, invalid_value: str, expected_error: str, requires_password_toggle: bool):
    await admin_page.verify_user_form_negative(ControlType.TEXT, field_label, invalid_value, expected_error, username=reusable_user.name, enable_toggle=requires_password_toggle)


async def test_edit_user_duplicate_username_validation(admin_page: AdminPage, reusable_user: ManagedRecord, managed_user: ManagedRecord):
    await admin_page.verify_user_form_negative(ControlType.TEXT, AdminField.USERNAME, reusable_user.name, ValidationMessage.ALREADY_EXISTS, username=managed_user.name)


async def test_edit_user_success(admin_page: AdminPage, managed_user: ManagedRecord):
    await admin_page.edit_and_verify_user(managed_user)


async def test_cancel_edit_user_preserves_original_details(admin_page: AdminPage, reusable_user: ManagedRecord):
    await admin_page.open_edit_record(reusable_user.name, AdminField.USERNAME, pre_action=admin_page.search_user)
    await admin_page.verify_heading(AdminData.EDIT_HEADING)
    await admin_page.set_control(ControlType.TEXT, AdminField.USERNAME, await AdminData.resolve_username())
    await admin_page.click_button(ButtonText.CANCEL)
    await admin_page.verify_row_state(reusable_user.name, pre_action=admin_page.search_user)


async def test_search_user_by_role_and_status(admin_page: AdminPage, reusable_user: ManagedRecord):
    try:
        filters = [(ControlType.TEXT, AdminField.USERNAME, reusable_user.name), (ControlType.DROPDOWN, AdminField.USER_ROLE, AdminData.DEFAULT_ROLE), (ControlType.DROPDOWN, AdminField.STATUS, AdminData.DEFAULT_STATUS)]
        await admin_page.apply_table_filter(ApiEndpoint.ADMIN_USERS, filters)
        await admin_page.verify_row_state(reusable_user.name)
    finally:
        await admin_page.apply_table_filter(ApiEndpoint.ADMIN_USERS)


@pytest.mark.parametrize("filters", [[(ControlType.TEXT, AdminField.USERNAME, AdminData.NON_EXISTENT_USERNAME)], [(ControlType.TEXT, AdminField.USERNAME, AdminData.NON_EXISTENT_USERNAME), (ControlType.DROPDOWN, AdminField.USER_ROLE, AdminData.UPDATED_ROLE)], [(ControlType.TEXT, AdminField.USERNAME, AdminData.NON_EXISTENT_USERNAME), (ControlType.DROPDOWN, AdminField.STATUS, AdminData.UPDATED_STATUS)]])
async def test_search_user_no_records_found(admin_page: AdminPage, filters: list[tuple[str, str, str]]):
    try:
        await admin_page.verify_no_records_for_filters(filters)
    finally:
        await admin_page.apply_table_filter(ApiEndpoint.ADMIN_USERS)


async def test_reset_button_clears_search_filters(admin_page: AdminPage, reusable_user: ManagedRecord):
    await admin_page.verify_reset_clears_search(reusable_user.name)


async def test_delete_user_cancel(admin_page: AdminPage, reusable_user: ManagedRecord):
    await admin_page.cancel_delete_row(reusable_user.name, pre_action=admin_page.search_user)


async def test_delete_user_modal_ui_and_x_close(admin_page: AdminPage, reusable_user: ManagedRecord):
    await admin_page.verify_delete_modal_and_close_with_x(reusable_user.name, pre_action=admin_page.search_user)


async def test_delete_user_success(admin_page: AdminPage, managed_user: ManagedRecord):
    await admin_page.delete_users(managed_user)


async def test_bulk_delete_users_success(admin_page: AdminPage, bulk_managed_users: list[ManagedRecord]):
    await admin_page.delete_users(*bulk_managed_users)


@pytest.mark.parametrize("sort_order", AdminData.SORT_ORDERS)
async def test_username_column_sorting(admin_page: AdminPage, managed_users: list[str], sort_order: str):
    await admin_page.verify_sorted_column(AdminField.USERNAME, sort_order, ApiEndpoint.ADMIN_USERS, expected_subset=managed_users)


async def test_system_users_heading_and_side_menu_navigation(admin_page: AdminPage):
    await admin_page.verify_heading(AdminData.PAGE_HEADING)
    await admin_page.navigate_to_route(AppRoute.DASHBOARD, wait_table=False)
    await admin_page.click_side_menu(AdminData.MENU_ADMIN)
    await admin_page.verify_heading(AdminData.PAGE_HEADING)


async def test_invalid_route_returns_not_found(admin_page: AdminPage):
    res = await admin_page.api_request("get", AppRoute.INVALID_ROUTE)
    assert res.status == HttpStatus.NOT_FOUND


async def test_all_module_routes_health(admin_page: AdminPage):
    await admin_page.verify_routes_status(*(r_name for r_name in AppRoute if r_name != AppRoute.INVALID_ROUTE))
