import pytest

from pages.job_title_page import JobTitlePage
from pages.login_page import LoginPage
from utils.test_data import JobTitleData, JobTitleField, ValidationMessage


@pytest.fixture(scope="module", autouse=True)
async def ensure_job_titles_ready(login_page: LoginPage, job_title_page: JobTitlePage):
    await login_page.ensure_logged_in()
    await job_title_page.navigate_to_job_titles()


@pytest.fixture(scope="module")
async def reusable_job_title(job_title_page: JobTitlePage):
    title = None
    try:
        await job_title_page.navigate_to_job_titles()
        title = await job_title_page.create_job_title(description=JobTitleData.DEFAULT_DESCRIPTION)
        yield title
    finally:
        if title:
            await job_title_page.cleanup_job_titles([title])


@pytest.fixture
async def managed_job_title(job_title_page: JobTitlePage):
    state = {"title": None}
    try:
        await job_title_page.navigate_to_job_titles()
        state["title"] = await job_title_page.create_job_title(description=JobTitleData.DEFAULT_DESCRIPTION, note=JobTitleData.DEFAULT_NOTE)
        yield state
    finally:
        if state["title"]:
            await job_title_page.cleanup_job_titles([state["title"]])


@pytest.fixture
async def managed_job_title_with_spec(job_title_page: JobTitlePage):
    state = {"title": None}
    spec_path = job_title_page.create_temp_spec_file(size_bytes=512)
    try:
        await job_title_page.navigate_to_job_titles()
        state["title"] = await job_title_page.create_job_title(description=JobTitleData.DEFAULT_DESCRIPTION, spec_file_path=spec_path, note=JobTitleData.DEFAULT_NOTE)
        yield state
    finally:
        job_title_page.remove_temp_file(spec_path)
        if state["title"]:
            await job_title_page.cleanup_job_titles([state["title"]])


@pytest.fixture
async def managed_job_titles(job_title_page: JobTitlePage):
    created_titles = []
    try:
        await job_title_page.navigate_to_job_titles()
        for title in JobTitleData.multiple_job_titles():
            created_titles.append(await job_title_page.create_job_title(job_title=title))
        yield created_titles
    finally:
        if created_titles:
            await job_title_page.cleanup_job_titles(created_titles)


async def test_navigate_to_job_titles(job_title_page: JobTitlePage):
    await job_title_page.navigate_to_job_titles()


@pytest.mark.parametrize("invalid_title, expected_error", JobTitleData.ADD_TITLE_VALIDATION_CASES)
async def test_add_job_title_name_validation(job_title_page: JobTitlePage, invalid_title: str, expected_error: str):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_add_job_title_form()
    await job_title_page.verify_title_negative(invalid_title, expected_error)
    await job_title_page.click_cancel()


@pytest.mark.parametrize("field_label, invalid_text, expected_error", JobTitleData.TEXTAREA_VALIDATION_CASES)
async def test_add_job_title_textarea_max_length_validation(job_title_page: JobTitlePage, field_label: str, invalid_text: str, expected_error: str):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_add_job_title_form()
    await job_title_page.enter_job_title(JobTitleData.random_job_title())
    await job_title_page.verify_textarea_negative(field_label, invalid_text, expected_error)
    await job_title_page.click_cancel()


async def test_add_job_title_oversized_specification_validation(job_title_page: JobTitlePage):
    oversized_path = job_title_page.create_temp_spec_file(size_bytes=1024 * 1024 + 100)
    try:
        await job_title_page.navigate_to_job_titles()
        await job_title_page.open_add_job_title_form()
        await job_title_page.verify_oversized_specification_negative(oversized_path)
        await job_title_page.click_cancel()
    finally:
        job_title_page.remove_temp_file(oversized_path)


async def test_add_job_title_duplicate_validation(job_title_page: JobTitlePage, reusable_job_title: str):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_add_job_title_form()
    await job_title_page.verify_title_negative(reusable_job_title, ValidationMessage.ALREADY_EXISTS)
    await job_title_page.click_cancel()


async def test_add_job_title_required_only_success(job_title_page: JobTitlePage):
    created_title = None
    try:
        await job_title_page.navigate_to_job_titles()
        created_title = await job_title_page.create_job_title()
        await job_title_page.verify_job_title_in_table(created_title)
    finally:
        if created_title:
            await job_title_page.cleanup_job_titles([created_title])


async def test_add_job_title_all_fields_with_spec_success(job_title_page: JobTitlePage, managed_job_title_with_spec: dict):
    await job_title_page.verify_job_title_in_table(managed_job_title_with_spec["title"])
    await job_title_page.verify_job_title_details(managed_job_title_with_spec["title"], expected_description=JobTitleData.DEFAULT_DESCRIPTION, expected_note=JobTitleData.DEFAULT_NOTE)


@pytest.mark.parametrize("invalid_title, expected_error", JobTitleData.EDIT_TITLE_VALIDATION_CASES)
async def test_edit_job_title_name_validation(job_title_page: JobTitlePage, reusable_job_title: str, invalid_title: str, expected_error: str):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_edit_job_title_form(reusable_job_title)
    await job_title_page.verify_title_negative(invalid_title, expected_error)
    await job_title_page.click_cancel()


@pytest.mark.parametrize("field_label, invalid_text, expected_error", JobTitleData.TEXTAREA_VALIDATION_CASES)
async def test_edit_job_title_textarea_max_length_validation(job_title_page: JobTitlePage, reusable_job_title: str, field_label: str, invalid_text: str, expected_error: str):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_edit_job_title_form(reusable_job_title)
    await job_title_page.verify_textarea_negative(field_label, invalid_text, expected_error)
    await job_title_page.click_cancel()


async def test_edit_job_title_duplicate_validation(job_title_page: JobTitlePage, reusable_job_title: str, managed_job_title: dict):
    await job_title_page.navigate_to_job_titles()
    await job_title_page.open_edit_job_title_form(managed_job_title["title"])
    await job_title_page.verify_title_negative(reusable_job_title, ValidationMessage.ALREADY_EXISTS)
    await job_title_page.click_cancel()


async def test_edit_job_title_all_fields_success(job_title_page: JobTitlePage, managed_job_title: dict):
    updated_title = await job_title_page.update_job_title(current_title=managed_job_title["title"], new_description=JobTitleData.UPDATED_DESCRIPTION, new_note=JobTitleData.UPDATED_NOTE)
    managed_job_title["title"] = updated_title
    await job_title_page.verify_job_title_in_table(updated_title)
    await job_title_page.verify_job_title_details(updated_title, expected_description=JobTitleData.UPDATED_DESCRIPTION, expected_note=JobTitleData.UPDATED_NOTE)


async def test_edit_job_title_replace_specification_success(job_title_page: JobTitlePage, managed_job_title_with_spec: dict):
    replacement_spec = job_title_page.create_temp_spec_file(size_bytes=256)
    try:
        updated_title = await job_title_page.update_job_title(current_title=managed_job_title_with_spec["title"], spec_action=JobTitleData.SPEC_ACTION_REPLACE, new_spec_file_path=replacement_spec)
        managed_job_title_with_spec["title"] = updated_title
        await job_title_page.verify_job_title_in_table(updated_title)
    finally:
        job_title_page.remove_temp_file(replacement_spec)


async def test_edit_job_title_delete_specification_success(job_title_page: JobTitlePage, managed_job_title_with_spec: dict):
    updated_title = await job_title_page.update_job_title(current_title=managed_job_title_with_spec["title"], spec_action=JobTitleData.SPEC_ACTION_DELETE)
    managed_job_title_with_spec["title"] = updated_title
    await job_title_page.verify_job_title_in_table(updated_title)


@pytest.mark.parametrize("sort_order", JobTitleData.SORT_ORDERS)
async def test_job_title_column_sorting(job_title_page: JobTitlePage, managed_job_titles: list[str], sort_order: str):
    await job_title_page.verify_column_sorting(JobTitleField.JOB_TITLE, sort_order)


async def test_delete_job_title_cancel(job_title_page: JobTitlePage, managed_job_title: dict):
    await job_title_page.cancel_delete_job_title(managed_job_title["title"])


async def test_delete_job_title_success(job_title_page: JobTitlePage, managed_job_title: dict):
    await job_title_page.delete_job_title(managed_job_title["title"])
    await job_title_page.verify_job_title_not_in_table(managed_job_title["title"])


async def test_delete_multiple_job_titles_success(job_title_page: JobTitlePage, managed_job_titles: list[str]):
    await job_title_page.delete_multiple_job_titles(managed_job_titles)
    for title in managed_job_titles:
        await job_title_page.verify_job_title_not_in_table(title)
