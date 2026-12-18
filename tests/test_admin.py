import pytest

from pages.admin_page import AdminPage
from pages.login_page import LoginPage
from utils.test_data import AdminData, AdminField, ApiEndpoint, AppRoute, ManagedRecord, ValidationMessage


@pytest.fixture(autouse=True)
async def ensure_admin_ready(login_page: LoginPage, admin_page: AdminPage):
    await login_page.ensure_logged_in()
    await admin_page.navigate_to_route(AppRoute.ADMIN_USERS)


@pytest.fixture(scope="module")
async def reusable_edit_user(login_page: LoginPage, admin_page: AdminPage):
    username = None
    try:
        await login_page.ensure_logged_in()
        username = await admin_page.create_user_via_api()
        yield username
    finally:
        await admin_page.delete_via_api(ApiEndpoint.ADMIN_USERS, "userName", username)


@pytest.fixture
async def managed_user(admin_page: AdminPage):
    user = ManagedRecord()
    try:
        user.rename(await admin_page.create_user_via_api())
        yield user
    finally:
        await admin_page.delete_via_api(ApiEndpoint.ADMIN_USERS, "userName", user.name)


@pytest.fixture
async def managed_users(admin_page: AdminPage):
    created_users = []
    try:
        for username in AdminData.sorting_usernames():
            created_users.append(await admin_page.create_user_via_api(username=username))
        yield created_users
    finally:
        await admin_page.delete_via_api(ApiEndpoint.ADMIN_USERS, "userName", *created_users)


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_add_user_dropdown_required_validation(admin_page: AdminPage, dropdown_label: str):
    await admin_page.verify_user_form_negative(dropdown_label)


@pytest.mark.parametrize("field_label, invalid_value, expected_error", AdminData.ADD_TEXT_VALIDATION_CASES)
async def test_add_user_text_field_validation(admin_page: AdminPage, field_label: str, invalid_value: str, expected_error: str):
    await admin_page.verify_user_form_negative(field_label, invalid_value, expected_error)


async def test_add_user_duplicate_username_validation(admin_page: AdminPage, reusable_edit_user: str):
    await admin_page.verify_user_form_negative(AdminField.USERNAME, reusable_edit_user, ValidationMessage.ALREADY_EXISTS)


async def test_add_user_invalid_employee_name_validation(admin_page: AdminPage):
    await admin_page.verify_user_form_negative(AdminField.EMPLOYEE_NAME, AdminData.INVALID_EMPLOYEE, ValidationMessage.INVALID)


async def test_add_user_success(admin_page: AdminPage):
    created_username = None
    try:
        created_username = await admin_page.create_user()
        await admin_page.verify_row_visible(created_username, pre_action=admin_page.search_user)
    finally:
        await admin_page.delete_via_api(ApiEndpoint.ADMIN_USERS, "userName", created_username)


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_edit_user_dropdown_required_validation(admin_page: AdminPage, reusable_edit_user: str, dropdown_label: str):
    await admin_page.verify_user_form_negative(dropdown_label, username=reusable_edit_user)


@pytest.mark.parametrize("field_label, invalid_value, expected_error, requires_password_toggle", AdminData.EDIT_TEXT_VALIDATION_CASES)
async def test_edit_user_text_field_validation(admin_page: AdminPage, reusable_edit_user: str, field_label: str, invalid_value: str, expected_error: str, requires_password_toggle: bool):
    await admin_page.verify_user_form_negative(field_label, invalid_value, expected_error, username=reusable_edit_user, enable_toggle=requires_password_toggle)


async def test_edit_user_duplicate_username_validation(admin_page: AdminPage, reusable_edit_user: str, managed_user: ManagedRecord):
    await admin_page.verify_user_form_negative(AdminField.USERNAME, reusable_edit_user, ValidationMessage.ALREADY_EXISTS, username=managed_user.name)


async def test_edit_user_success(admin_page: AdminPage, managed_user: ManagedRecord):
    await admin_page.edit_and_verify_user(managed_user)


async def test_delete_user_cancel(admin_page: AdminPage, managed_user: ManagedRecord):
    await admin_page.cancel_delete_row(managed_user.name, pre_action=admin_page.search_user)


async def test_delete_user_success(admin_page: AdminPage, managed_user: ManagedRecord):
    await admin_page.delete_users(managed_user)


@pytest.mark.parametrize("sort_order", AdminData.SORT_ORDERS)
async def test_username_column_sorting(admin_page: AdminPage, managed_users: list[str], sort_order: str):
    await admin_page.verify_sorted_column(AdminField.USERNAME, sort_order, ApiEndpoint.ADMIN_USERS)


async def test_admin_menu_redirection(admin_page: AdminPage):
    await admin_page.verify_link_navigation(admin_page.SIDE_MENU_ITEM, AppRoute.ADMIN_USERS, AdminData.HEADER_ADMIN, AdminData.MENU_ADMIN)
