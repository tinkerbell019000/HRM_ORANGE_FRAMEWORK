import asyncio

import pytest

from pages.job_category_page import JobCategoryPage
from pages.login_page import LoginPage
from utils.test_data import ApiEndpoint, AppRoute, ButtonText, ControlType, JobCategoryData, JobCategoryField, ManagedRecord, ValidationMessage


@pytest.fixture(autouse=True)
async def ensure_job_category_ready(login_page: LoginPage, job_category_page: JobCategoryPage):
    await login_page.ensure_logged_in()
    await job_category_page.navigate_to_route(AppRoute.JOB_CATEGORIES)


@pytest.fixture(scope="module")
async def reusable_category(login_page: LoginPage, job_category_page: JobCategoryPage):
    record = ManagedRecord()
    try:
        await login_page.ensure_logged_in()
        record = await job_category_page.create_category_record_via_api()
        await job_category_page.reload_route(AppRoute.JOB_CATEGORIES)
        yield record
    finally:
        await job_category_page.delete_by_ids(ApiEndpoint.JOB_CATEGORIES, record.record_id)


@pytest.fixture
async def managed_category(job_category_page: JobCategoryPage):
    record = ManagedRecord()
    try:
        record = await job_category_page.create_category_record_via_api()
        await job_category_page.reload_route(AppRoute.JOB_CATEGORIES)
        yield record
    finally:
        await job_category_page.delete_by_ids(ApiEndpoint.JOB_CATEGORIES, record.record_id)


@pytest.fixture
async def bulk_managed_categories(job_category_page: JobCategoryPage):
    records: list[ManagedRecord] = []
    try:
        records = list(await asyncio.gather(*(job_category_page.create_category_record_via_api(name=n) for n in await JobCategoryData.bulk_names())))
        await job_category_page.reload_route(AppRoute.JOB_CATEGORIES)
        yield records
    finally:
        await job_category_page.delete_by_ids(ApiEndpoint.JOB_CATEGORIES, *(r.record_id for r in records))


@pytest.mark.parametrize("control_type, field_label, invalid_value, expected_error", JobCategoryData.NEGATIVE_CASES)
async def test_add_job_category_text_field_validation(job_category_page: JobCategoryPage, control_type: str, field_label: str, invalid_value: str | None, expected_error: str):
    await job_category_page.verify_form_negative(control_type, field_label, invalid_value, expected_error)


@pytest.mark.parametrize("transform", [str, str.upper])
async def test_add_job_category_duplicate_name_validation(job_category_page: JobCategoryPage, reusable_category: ManagedRecord, transform):
    await job_category_page.verify_form_negative(ControlType.TEXT, JobCategoryField.NAME, transform(reusable_category.name), ValidationMessage.ALREADY_EXISTS)


async def test_add_job_category_success(job_category_page: JobCategoryPage):
    created_name = None
    try:
        created_name = await job_category_page.create_category()
        await job_category_page.verify_row_state(created_name)
    finally:
        await job_category_page.delete_via_api(ApiEndpoint.JOB_CATEGORIES, "name", created_name)


async def test_cancel_add_job_category_does_not_create_record(job_category_page: JobCategoryPage):
    candidate = await JobCategoryData.resolve_name()
    await job_category_page.open_add_form()
    await job_category_page.verify_heading(JobCategoryData.ADD_HEADING)
    await job_category_page.set_control(ControlType.TEXT, JobCategoryField.NAME, candidate)
    await job_category_page.click_button(ButtonText.CANCEL)
    await job_category_page.verify_row_state(candidate, visible=False)


async def test_cancel_edit_job_category_preserves_original_details(job_category_page: JobCategoryPage, reusable_category: ManagedRecord):
    candidate = await JobCategoryData.resolve_name()
    await job_category_page.open_edit_record(reusable_category.name, JobCategoryField.NAME)
    await job_category_page.verify_heading(JobCategoryData.EDIT_HEADING)
    await job_category_page.set_control(ControlType.TEXT, JobCategoryField.NAME, candidate)
    await job_category_page.click_button(ButtonText.CANCEL)
    await job_category_page.verify_row_state(reusable_category.name, visible=True)
    await job_category_page.verify_row_state(candidate, visible=False)


@pytest.mark.parametrize("control_type, field_label, invalid_value, expected_error", JobCategoryData.NEGATIVE_CASES)
async def test_edit_job_category_text_field_validation(job_category_page: JobCategoryPage, reusable_category: ManagedRecord, control_type: str, field_label: str, invalid_value: str | None, expected_error: str):
    await job_category_page.verify_form_negative(control_type, field_label, invalid_value, expected_error, category_name=reusable_category.name)


@pytest.mark.parametrize("transform", [str, str.upper])
async def test_edit_job_category_duplicate_name_validation(job_category_page: JobCategoryPage, reusable_category: ManagedRecord, managed_category: ManagedRecord, transform):
    await job_category_page.verify_form_negative(ControlType.TEXT, JobCategoryField.NAME, transform(reusable_category.name), ValidationMessage.ALREADY_EXISTS, category_name=managed_category.name)


async def test_edit_job_category_success(job_category_page: JobCategoryPage, managed_category: ManagedRecord):
    await job_category_page.edit_and_verify_category(managed_category)


async def test_delete_job_category_cancel(job_category_page: JobCategoryPage, reusable_category: ManagedRecord):
    await job_category_page.cancel_delete_row(reusable_category.name)


async def test_delete_job_category_modal_ui_and_x_close(job_category_page: JobCategoryPage, reusable_category: ManagedRecord):
    await job_category_page.verify_delete_modal_and_close_with_x(reusable_category.name)


async def test_delete_job_category_success(job_category_page: JobCategoryPage, managed_category: ManagedRecord):
    await job_category_page.delete_categories(managed_category)


async def test_bulk_delete_job_categories_success(job_category_page: JobCategoryPage, bulk_managed_categories: list[ManagedRecord]):
    await job_category_page.delete_categories(*bulk_managed_categories)


async def test_job_categories_heading_and_top_menu_navigation(job_category_page: JobCategoryPage):
    await job_category_page.verify_heading(JobCategoryData.PAGE_HEADING)
    await job_category_page.navigate_to_route(AppRoute.ADMIN_USERS)
    await job_category_page.navigate_top_menu(JobCategoryData.TOP_MENU_JOB, JobCategoryData.SUB_MENU_CATEGORIES)
    await job_category_page.verify_heading(JobCategoryData.PAGE_HEADING)


async def test_all_module_routes_health(job_category_page: JobCategoryPage):
    await job_category_page.verify_routes_status(*(r for r in AppRoute if r != AppRoute.INVALID_ROUTE))
