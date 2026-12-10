import pytest
from pages.login_page import LoginPage
from pages.job_categories_page import JobCategoriesPage
from utils.test_data import JobCategoryData


@pytest.fixture(scope="module", autouse=True)
async def ensure_job_categories_ready(login_page: LoginPage, job_categories_page: JobCategoriesPage):
    await login_page.ensure_logged_in()
    await job_categories_page.navigate_to_job_categories()


@pytest.fixture(scope="module")
async def reusable_edit_category(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    name = await job_categories_page.create_job_category()
    yield name
    await job_categories_page.navigate_to_job_categories()
    await job_categories_page.delete_job_category(name)


@pytest.mark.parametrize("invalid_name, expected_error", JobCategoryData.ADD_NAME_VALIDATION_CASES)
async def test_add_job_category_negative_validations(job_categories_page: JobCategoriesPage, invalid_name: str, expected_error: str):
    await job_categories_page.navigate_to_job_categories()
    await job_categories_page.open_add_form()
    await job_categories_page.verify_name_negative(invalid_name, expected_error)
    await job_categories_page.click_cancel()


async def test_add_job_category_duplicate_validation(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_name = await job_categories_page.create_job_category()
    try:
        await job_categories_page.open_add_form()
        await job_categories_page.verify_name_negative(created_name, JobCategoryData.ERR_ALREADY_EXISTS)
        await job_categories_page.click_cancel()
    finally:
        await job_categories_page.navigate_to_job_categories()
        await job_categories_page.delete_job_category(created_name)


async def test_add_job_category_success(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_name = await job_categories_page.create_job_category()
    try:
        await job_categories_page.verify_category_visible(created_name)
    finally:
        await job_categories_page.navigate_to_job_categories()
        await job_categories_page.delete_job_category(created_name)


@pytest.mark.parametrize("invalid_name, expected_error", JobCategoryData.EDIT_NAME_VALIDATION_CASES)
async def test_edit_job_category_negative_validations(job_categories_page: JobCategoriesPage, reusable_edit_category: str, invalid_name: str, expected_error: str):
    await job_categories_page.navigate_to_job_categories()
    await job_categories_page.open_edit_form(reusable_edit_category)
    await job_categories_page.verify_name_negative(invalid_name, expected_error)
    await job_categories_page.click_cancel()


async def test_edit_job_category_duplicate_validation(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    first_name = await job_categories_page.create_job_category()
    second_name = await job_categories_page.create_job_category()
    try:
        await job_categories_page.open_edit_form(second_name)
        await job_categories_page.verify_name_negative(first_name, JobCategoryData.ERR_ALREADY_EXISTS)
        await job_categories_page.click_cancel()
    finally:
        await job_categories_page.navigate_to_job_categories()
        await job_categories_page.delete_multiple_job_categories([first_name, second_name])


async def test_edit_job_category_success(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    active_name = await job_categories_page.create_job_category()
    try:
        active_name = await job_categories_page.update_job_category(current_name=active_name)
        await job_categories_page.verify_category_visible(active_name)
    finally:
        await job_categories_page.navigate_to_job_categories()
        await job_categories_page.delete_job_category(active_name)


async def test_delete_single_job_category_cancel(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_name = await job_categories_page.create_job_category()
    try:
        await job_categories_page.cancel_delete_job_category(created_name)
    finally:
        await job_categories_page.navigate_to_job_categories()
        await job_categories_page.delete_job_category(created_name)


async def test_delete_single_job_category_success(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_name = await job_categories_page.create_job_category()
    await job_categories_page.delete_job_category(created_name)


async def test_delete_multiple_job_categories_cancel(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_names = []
    try:
        for name in JobCategoryData.multiple_category_names():
            created_names.append(await job_categories_page.create_job_category(name))
        await job_categories_page.cancel_delete_multiple_job_categories(created_names)
    finally:
        if created_names:
            await job_categories_page.navigate_to_job_categories()
            await job_categories_page.delete_multiple_job_categories(created_names)


async def test_delete_multiple_job_categories_success(job_categories_page: JobCategoriesPage):
    await job_categories_page.navigate_to_job_categories()
    created_names = []
    try:
        for name in JobCategoryData.multiple_category_names():
            created_names.append(await job_categories_page.create_job_category(name))
        await job_categories_page.delete_multiple_job_categories(created_names)
        created_names.clear()
    finally:
        if created_names:
            await job_categories_page.navigate_to_job_categories()
            await job_categories_page.delete_multiple_job_categories(created_names)
