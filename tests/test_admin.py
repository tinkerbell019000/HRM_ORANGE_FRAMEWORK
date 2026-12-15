import pytest

from pages.admin_page import AdminPage
from pages.login_page import LoginPage
from utils.test_data import AdminData, AdminField, ValidationMessage


@pytest.fixture(scope="module", autouse=True)
async def ensure_admin_logged_in(login_page: LoginPage, admin_page: AdminPage):
    await login_page.ensure_logged_in()
    await admin_page.navigate_to_admin()


@pytest.fixture(scope="module")
async def reusable_edit_user(admin_page: AdminPage):
    username = None
    try:
        await admin_page.navigate_to_admin()
        username = await admin_page.create_user()
        yield username
    finally:
        if username:
            await admin_page.delete_user(username)


@pytest.fixture
async def managed_user(admin_page: AdminPage):
    user_state = {"username": None}
    try:
        await admin_page.navigate_to_admin()
        user_state["username"] = await admin_page.create_user()
        yield user_state
    finally:
        if user_state["username"]:
            await admin_page.delete_user(user_state["username"])


@pytest.fixture
async def managed_users(admin_page: AdminPage):
    batch_prefix, usernames = AdminData.sorting_usernames()
    created_users = []
    try:
        await admin_page.navigate_to_admin()
        for username in usernames:
            created_users.append(await admin_page.create_user(username=username))
        yield batch_prefix, created_users
    finally:
        if created_users:
            await admin_page.delete_users(created_users, batch_prefix)


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_add_user_dropdown_required_validation(admin_page: AdminPage, dropdown_label: str):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    await admin_page.verify_dropdown_negative(dropdown_label, ValidationMessage.REQUIRED)
    await admin_page.click_cancel()


@pytest.mark.parametrize("field_label, invalid_value, expected_error", AdminData.ADD_TEXT_VALIDATION_CASES)
async def test_add_user_text_field_validation(admin_page: AdminPage, field_label: str, invalid_value: str, expected_error: str):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    if field_label == AdminField.CONFIRM_PASSWORD:
        await admin_page.enter_text_field(AdminField.PASSWORD, AdminData.VALID_PASSWORD)
    await admin_page.verify_text_field_negative(field_label, invalid_value, expected_error)
    await admin_page.click_cancel()


async def test_add_user_invalid_employee_name_validation(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    await admin_page.verify_employee_autocomplete_negative()
    await admin_page.click_cancel()


async def test_add_user_success(admin_page: AdminPage, managed_user: dict):
    await admin_page.verify_user_in_table(managed_user["username"])


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_edit_user_dropdown_required_validation(admin_page: AdminPage, reusable_edit_user: str, dropdown_label: str):
    await admin_page.navigate_to_admin()
    await admin_page.open_edit_user_form(reusable_edit_user)
    await admin_page.verify_dropdown_negative(dropdown_label, ValidationMessage.REQUIRED)
    await admin_page.click_cancel()


@pytest.mark.parametrize("field_label, invalid_value, expected_error, requires_password_toggle", AdminData.EDIT_TEXT_VALIDATION_CASES)
async def test_edit_user_text_field_validation(admin_page: AdminPage, reusable_edit_user: str, field_label: str, invalid_value: str, expected_error: str, requires_password_toggle: bool):
    await admin_page.navigate_to_admin()
    await admin_page.open_edit_user_form(reusable_edit_user)
    if requires_password_toggle:
        await admin_page.enable_change_password()
    if field_label == AdminField.CONFIRM_PASSWORD:
        await admin_page.enter_text_field(AdminField.PASSWORD, AdminData.VALID_PASSWORD)
    await admin_page.verify_text_field_negative(field_label, invalid_value, expected_error)
    await admin_page.click_cancel()


async def test_edit_user_success(admin_page: AdminPage, managed_user: dict):
    updated_username = await admin_page.update_user(current_username=managed_user["username"])
    managed_user["username"] = updated_username
    await admin_page.verify_user_in_table(updated_username)


async def test_delete_user_cancel(admin_page: AdminPage, managed_user: dict):
    await admin_page.cancel_delete_user(managed_user["username"])


async def test_delete_user_success(admin_page: AdminPage, managed_user: dict):
    await admin_page.delete_user(managed_user["username"])


@pytest.mark.parametrize("sort_order", AdminData.SORT_ORDERS)
async def test_username_column_sorting(admin_page: AdminPage, managed_users: tuple[str, list[str]], sort_order: str):
    batch_prefix, _ = managed_users
    await admin_page.search_user(batch_prefix)
    await admin_page.verify_column_sorting(AdminField.USERNAME, sort_order)
