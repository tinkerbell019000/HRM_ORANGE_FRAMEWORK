import pytest

from pages.job_category_page import JobCategoryPage
from pages.login_page import LoginPage
from utils.test_data import JobCategoryData, ValidationMessage


@pytest.fixture(scope="module", autouse=True)
async def ensure_job_categories_ready(login_page: LoginPage, job_category_page: JobCategoryPage):
    await login_page.ensure_logged_in()
    await job_category_page.navigate_to_job_categories()


@pytest.fixture(scope="module")
async def reusable_category(job_category_page: JobCategoryPage):
    category_name = None
    try:
        await job_category_page.navigate_to_job_categories()
        category_name = await job_category_page.create_job_category()
        yield category_name
    finally:
        if category_name:
            await job_category_page.cleanup_job_categories([category_name])


@pytest.fixture
async def managed_category(job_category_page: JobCategoryPage):
    category_state = {"name": None}
    try:
        await job_category_page.navigate_to_job_categories()
        category_state["name"] = await job_category_page.create_job_category()
        yield category_state
    finally:
        if category_state["name"]:
            await job_category_page.cleanup_job_categories([category_state["name"]])


@pytest.fixture
async def managed_categories(job_category_page: JobCategoryPage):
    created_categories = []
    try:
        await job_category_page.navigate_to_job_categories()
        for name in JobCategoryData.multiple_category_names():
            created_categories.append(await job_category_page.create_job_category(name))
        yield created_categories
    finally:
        if created_categories:
            await job_category_page.cleanup_job_categories(created_categories)


async def test_navigate_to_job_categories(job_category_page: JobCategoryPage):
    await job_category_page.navigate_to_job_categories()


@pytest.mark.parametrize("invalid_name, expected_error", JobCategoryData.ADD_NAME_VALIDATION_CASES)
async def test_add_job_category_name_validation(job_category_page: JobCategoryPage, invalid_name: str, expected_error: str):
    await job_category_page.navigate_to_job_categories()
    await job_category_page.open_add_category_form()
    await job_category_page.verify_name_negative(invalid_name, expected_error)
    await job_category_page.click_cancel()


async def test_add_job_category_duplicate_validation(job_category_page: JobCategoryPage, reusable_category: str):
    await job_category_page.navigate_to_job_categories()
    await job_category_page.open_add_category_form()
    await job_category_page.verify_name_negative(reusable_category, ValidationMessage.ALREADY_EXISTS)
    await job_category_page.click_cancel()


async def test_add_job_category_success(job_category_page: JobCategoryPage, managed_category: dict):
    await job_category_page.verify_category_in_table(managed_category["name"])


@pytest.mark.parametrize("invalid_name, expected_error", JobCategoryData.EDIT_NAME_VALIDATION_CASES)
async def test_edit_job_category_name_validation(job_category_page: JobCategoryPage, reusable_category: str, invalid_name: str, expected_error: str):
    await job_category_page.navigate_to_job_categories()
    await job_category_page.open_edit_category_form(reusable_category)
    await job_category_page.verify_name_negative(invalid_name, expected_error)
    await job_category_page.click_cancel()


async def test_edit_job_category_duplicate_validation(job_category_page: JobCategoryPage, reusable_category: str, managed_category: dict):
    await job_category_page.navigate_to_job_categories()
    await job_category_page.open_edit_category_form(managed_category["name"])
    await job_category_page.verify_name_negative(reusable_category, ValidationMessage.ALREADY_EXISTS)
    await job_category_page.click_cancel()


async def test_edit_job_category_success(job_category_page: JobCategoryPage, managed_category: dict):
    updated_name = await job_category_page.update_job_category(current_name=managed_category["name"])
    managed_category["name"] = updated_name
    await job_category_page.verify_category_in_table(updated_name)


async def test_delete_job_category_cancel(job_category_page: JobCategoryPage, managed_category: dict):
    await job_category_page.cancel_delete_job_category(managed_category["name"])


async def test_delete_job_category_success(job_category_page: JobCategoryPage, managed_category: dict):
    await job_category_page.delete_job_category(managed_category["name"])
    await job_category_page.verify_category_not_in_table(managed_category["name"])


async def test_delete_multiple_job_categories_success(job_category_page: JobCategoryPage, managed_categories: list[str]):
    await job_category_page.delete_multiple_job_categories(managed_categories)
    for name in managed_categories:
        await job_category_page.verify_category_not_in_table(name)
