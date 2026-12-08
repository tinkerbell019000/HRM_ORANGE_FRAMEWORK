import pytest
from pages.login_page import LoginPage
from pages.admin_page import AdminPage
from utils.test_data import AdminData


@pytest.fixture(scope="module", autouse=True)
async def ensure_admin_logged_in(login_page: LoginPage, admin_page: AdminPage):
    await login_page.login()
    await login_page.verify_login_success()
    await admin_page.navigate_to_admin()


@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_add_user_dropdown_required_validation(admin_page: AdminPage, dropdown_label: str):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    await admin_page.verify_dropdown_negative(dropdown_label, AdminData.ERR_REQUIRED)
    await admin_page.click_cancel()


@pytest.mark.parametrize("field_label, invalid_value, expected_error", AdminData.ADD_TEXT_VALIDATION_CASES)
async def test_add_user_text_field_validation(admin_page: AdminPage, field_label: str, invalid_value: str, expected_error: str):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    if field_label == "Confirm Password":
        await admin_page.enter_text_field("Password", AdminData.VALID_PASSWORD)
    await admin_page.verify_text_field_negative(field_label, invalid_value, expected_error)
    await admin_page.click_cancel()


async def test_add_user_invalid_employee_name_validation(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    await admin_page.open_add_user_form()
    await admin_page.verify_employee_autocomplete_negative()
    await admin_page.click_cancel()


async def test_add_user_success(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    created_username = await admin_page.create_user()
    try:
        await admin_page.verify_user_in_table(created_username)
    finally:
        await admin_page.navigate_to_admin()
        await admin_page.delete_user(created_username)

@pytest.mark.parametrize("dropdown_label", AdminData.DROPDOWN_REQUIRED_CASES)
async def test_edit_user_dropdown_required_validation(admin_page: AdminPage, dropdown_label: str):
    await admin_page.navigate_to_admin()
    created_username = await admin_page.create_user()
    try:
        await admin_page.open_edit_user_form(created_username)
        await admin_page.verify_dropdown_negative(dropdown_label, AdminData.ERR_REQUIRED)
        await admin_page.click_cancel()
    finally:
        await admin_page.navigate_to_admin()
        await admin_page.delete_user(created_username)


@pytest.mark.parametrize(
    "field_label, invalid_value, expected_error, requires_password_toggle",
    AdminData.EDIT_TEXT_VALIDATION_CASES,
)
async def test_edit_user_text_field_validation(
    admin_page: AdminPage,
    field_label: str,
    invalid_value: str,
    expected_error: str,
    requires_password_toggle: bool,
):
    await admin_page.navigate_to_admin()
    created_username = await admin_page.create_user()
    try:
        await admin_page.open_edit_user_form(created_username)
        if requires_password_toggle:
            await admin_page.enable_change_password()
        if field_label == "Confirm Password":
            await admin_page.enter_text_field("Password", AdminData.VALID_PASSWORD)
        await admin_page.verify_text_field_negative(field_label, invalid_value, expected_error)
        await admin_page.click_cancel()
    finally:
        await admin_page.navigate_to_admin()
        await admin_page.delete_user(created_username)


async def test_edit_user_success(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    active_username = await admin_page.create_user()
    try:
        active_username = await admin_page.update_user(current_username=active_username)
        await admin_page.verify_user_in_table(active_username)
    finally:
        await admin_page.navigate_to_admin()
        await admin_page.delete_user(active_username)


async def test_delete_user_cancel(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    created_username = await admin_page.create_user()
    try:
        await admin_page.cancel_delete_user(created_username)
    finally:
        await admin_page.navigate_to_admin()
        await admin_page.delete_user(created_username)


async def test_delete_user_success(admin_page: AdminPage):
    await admin_page.navigate_to_admin()
    created_username = await admin_page.create_user()
    await admin_page.delete_user(created_username)


@pytest.mark.parametrize("sort_order", AdminData.SORT_ORDERS)
async def test_username_column_sorting(admin_page: AdminPage, sort_order: str):
    batch_prefix, usernames = AdminData.sorting_usernames()
    created_users = []

    await admin_page.navigate_to_admin()
    try:
        for username in usernames:
            created_users.append(await admin_page.create_user(username=username))
        await admin_page.search_user(batch_prefix)
        await admin_page.verify_column_sorting("Username", sort_order)
    finally:
        await admin_page.delete_users(created_users)
