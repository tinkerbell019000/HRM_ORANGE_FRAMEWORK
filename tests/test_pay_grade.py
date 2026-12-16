import pytest

from pages.login_page import LoginPage
from pages.pay_grade_page import PayGradePage
from utils.test_data import PayGradeData, PayGradeField, ValidationMessage


@pytest.fixture(scope="module", autouse=True)
async def ensure_pay_grades_ready(login_page: LoginPage, pay_grade_page: PayGradePage):
    await login_page.ensure_logged_in()
    await pay_grade_page.navigate_to_pay_grades()


@pytest.fixture(scope="module")
async def reusable_pay_grade(pay_grade_page: PayGradePage):
    grade_name = None
    try:
        await pay_grade_page.navigate_to_pay_grades()
        grade_name = await pay_grade_page.create_pay_grade()
        await pay_grade_page.navigate_to_pay_grades()
        yield grade_name
    finally:
        if grade_name:
            await pay_grade_page.cleanup_pay_grades([grade_name])


@pytest.fixture
async def managed_pay_grade(pay_grade_page: PayGradePage):
    state = {"name": None}
    try:
        await pay_grade_page.navigate_to_pay_grades()
        state["name"] = await pay_grade_page.create_pay_grade()
        yield state
    finally:
        if state["name"]:
            await pay_grade_page.cleanup_pay_grades([state["name"]])


@pytest.fixture
async def managed_pay_grades(pay_grade_page: PayGradePage):
    created_grades = []
    try:
        for name in PayGradeData.multiple_pay_grade_names():
            await pay_grade_page.navigate_to_pay_grades()
            created_grades.append(await pay_grade_page.create_pay_grade(name))
        await pay_grade_page.navigate_to_pay_grades()
        yield created_grades
    finally:
        if created_grades:
            await pay_grade_page.cleanup_pay_grades(created_grades)


async def test_navigate_to_pay_grades(pay_grade_page: PayGradePage):
    await pay_grade_page.navigate_to_pay_grades()


@pytest.mark.parametrize("invalid_name, expected_error", PayGradeData.ADD_NAME_VALIDATION_CASES)
async def test_add_pay_grade_name_validation(pay_grade_page: PayGradePage, invalid_name: str, expected_error: str):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_add_pay_grade_form()
    await pay_grade_page.verify_name_negative(invalid_name, expected_error)
    await pay_grade_page.click_cancel()


async def test_add_pay_grade_duplicate_validation(pay_grade_page: PayGradePage, reusable_pay_grade: str):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_add_pay_grade_form()
    await pay_grade_page.verify_name_negative(reusable_pay_grade, ValidationMessage.ALREADY_EXISTS)
    await pay_grade_page.click_cancel()


async def test_add_pay_grade_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.verify_pay_grade_in_table(managed_pay_grade["name"])


@pytest.mark.parametrize("invalid_name, expected_error", PayGradeData.EDIT_NAME_VALIDATION_CASES)
async def test_edit_pay_grade_name_validation(pay_grade_page: PayGradePage, reusable_pay_grade: str, invalid_name: str, expected_error: str):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_edit_pay_grade_form(reusable_pay_grade)
    await pay_grade_page.verify_name_negative(invalid_name, expected_error)
    await pay_grade_page.click_cancel()


async def test_edit_pay_grade_duplicate_validation(pay_grade_page: PayGradePage, reusable_pay_grade: str, managed_pay_grade: dict):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_edit_pay_grade_form(managed_pay_grade["name"])
    await pay_grade_page.verify_name_negative(reusable_pay_grade, ValidationMessage.ALREADY_EXISTS)
    await pay_grade_page.click_cancel()


async def test_edit_pay_grade_name_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.navigate_to_pay_grades()
    updated_name = await pay_grade_page.update_pay_grade_name(current_name=managed_pay_grade["name"])
    managed_pay_grade["name"] = updated_name
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.verify_pay_grade_in_table(updated_name)


async def test_assign_currency_required_validation(pay_grade_page: PayGradePage, reusable_pay_grade: str):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_edit_pay_grade_form(reusable_pay_grade)
    await pay_grade_page.verify_currency_negative(PayGradeField.CURRENCY, ValidationMessage.REQUIRED)
    await pay_grade_page.click_cancel()


@pytest.mark.parametrize("error_field, min_salary, max_salary, expected_error", PayGradeData.CURRENCY_SALARY_VALIDATION_CASES)
async def test_assign_currency_salary_validation(pay_grade_page: PayGradePage, reusable_pay_grade: str, error_field: str, min_salary: str, max_salary: str, expected_error: str):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.open_edit_pay_grade_form(reusable_pay_grade)
    await pay_grade_page.verify_currency_negative(error_field, expected_error, PayGradeData.CURRENCY_USD, min_salary, max_salary)
    await pay_grade_page.click_cancel()


async def test_assign_currency_without_optional_salaries_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.add_currency(PayGradeData.CURRENCY_USD, min_salary=PayGradeData.EMPTY_SALARY, max_salary=PayGradeData.EMPTY_SALARY)
    await pay_grade_page.verify_row_visible(PayGradeData.CURRENCY_USD_LABEL)
    await pay_grade_page.delete_currency(PayGradeData.CURRENCY_USD_LABEL)


async def test_edit_currency_salary_validation(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.add_currency(PayGradeData.CURRENCY_USD, PayGradeData.MIN_SALARY_DEFAULT, PayGradeData.MAX_SALARY_DEFAULT)
    await pay_grade_page.verify_edit_currency_salary_negative(PayGradeData.CURRENCY_USD_LABEL)


async def test_assign_edit_and_delete_currency_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.add_currency(PayGradeData.CURRENCY_USD, PayGradeData.MIN_SALARY_DEFAULT, PayGradeData.MAX_SALARY_DEFAULT)
    await pay_grade_page.verify_row_visible(PayGradeData.CURRENCY_USD_LABEL)
    await pay_grade_page.edit_currency_salary(PayGradeData.CURRENCY_USD_LABEL, PayGradeData.MIN_SALARY_UPDATED, PayGradeData.MAX_SALARY_UPDATED)
    await pay_grade_page.cancel_delete_row(PayGradeData.CURRENCY_USD_LABEL)
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.verify_pay_grade_in_table(managed_pay_grade["name"], expected_currency=PayGradeData.CURRENCY_USD_LABEL)
    await pay_grade_page.open_edit_pay_grade_form(managed_pay_grade["name"])
    await pay_grade_page.delete_currency(PayGradeData.CURRENCY_USD_LABEL)


async def test_assign_and_bulk_delete_multiple_currencies_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.add_currency(PayGradeData.CURRENCY_USD, PayGradeData.MIN_SALARY_DEFAULT, PayGradeData.MAX_SALARY_DEFAULT)
    await pay_grade_page.add_currency(PayGradeData.CURRENCY_EUR, PayGradeData.MIN_SALARY_DEFAULT, PayGradeData.MAX_SALARY_DEFAULT)
    await pay_grade_page.delete_multiple_currencies([PayGradeData.CURRENCY_USD_LABEL, PayGradeData.CURRENCY_EUR_LABEL])


async def test_delete_pay_grade_cancel(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.navigate_to_pay_grades()
    await pay_grade_page.cancel_delete_row(managed_pay_grade["name"])


async def test_delete_pay_grade_success(pay_grade_page: PayGradePage, managed_pay_grade: dict):
    await pay_grade_page.delete_pay_grade(managed_pay_grade["name"])
    await pay_grade_page.verify_row_hidden(managed_pay_grade["name"])


async def test_delete_multiple_pay_grades_success(pay_grade_page: PayGradePage, managed_pay_grades: list[str]):
    await pay_grade_page.delete_multiple_pay_grades(managed_pay_grades)
    for name in managed_pay_grades:
        await pay_grade_page.verify_row_hidden(name)
