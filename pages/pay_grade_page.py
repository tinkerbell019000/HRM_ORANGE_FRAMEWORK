from pages.base_page import BasePage
from utils.logger import get_logger
from utils.test_data import ApiEndpoint, AppRoute, ButtonText, PayGradeData, PayGradeField, ValidationMessage

logger = get_logger(__name__)


class PayGradePage(BasePage):
    async def navigate_to_pay_grades(self):
        await self.navigate_to_route(AppRoute.PAY_GRADES)

    async def open_add_pay_grade_form(self):
        await self.click_button(ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, PayGradeField.NAME)

    async def open_edit_pay_grade_form(self, grade_name: str):
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, grade_name)
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, grade_name, "last")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, grade_name, PayGradeField.NAME)
        await self.actions.waits.wait_for_element_visible(self.SECTION_HEADER, PayGradeData.SECTION_CURRENCIES)

    async def verify_name_negative(self, invalid_name: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.verify_field_negative(PayGradeField.NAME, invalid_name, expected_error)

    async def create_pay_grade(self, grade_name: str = None) -> str:
        target_name = grade_name or PayGradeData.random_pay_grade_name()
        logger.info(f"Creating pay grade: {target_name}")
        await self.open_add_pay_grade_form()
        await self.enter_field_by_label(PayGradeField.NAME, target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, PayGradeField.NAME)
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, ApiEndpoint.PAY_GRADES, method="POST")
        await self.asserts.assert_url(AppRoute.PAY_GRADE_EDIT, exact=False)
        await self.actions.waits.wait_for_element_visible(self.SECTION_HEADER, PayGradeData.SECTION_CURRENCIES)
        return target_name

    async def update_pay_grade_name(self, current_name: str, new_name: str = None) -> str:
        target_name = new_name or PayGradeData.random_pay_grade_name("UpdGrd")
        logger.info(f"Updating pay grade '{current_name}' -> '{target_name}'")
        await self.open_edit_pay_grade_form(current_name)
        await self.enter_field_by_label(PayGradeField.NAME, target_name)
        await self.actions.waits.wait_for_element_hidden(self.FIELD_ERROR_BY_LABEL, PayGradeField.NAME)
        await self.actions.click_and_wait_for_api(self.FORM_BUTTON, ApiEndpoint.PAY_GRADES, PayGradeField.NAME, ButtonText.SAVE, method="PUT")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, target_name, PayGradeField.NAME)
        return target_name

    async def open_add_currency_form(self):
        await self.actions.click_on_element(self.SECTION_BUTTON, PayGradeData.SECTION_CURRENCIES, ButtonText.ADD)
        await self.actions.waits.wait_for_element_visible(self.DROPDOWN_BY_LABEL, PayGradeField.CURRENCY)

    async def enter_salary_range(self, min_salary: str = PayGradeData.EMPTY_SALARY, max_salary: str = PayGradeData.EMPTY_SALARY):
        await self.enter_field_by_label(PayGradeField.MINIMUM_SALARY, min_salary)
        await self.enter_field_by_label(PayGradeField.MAXIMUM_SALARY, max_salary)

    async def verify_currency_negative(self, error_field: str, expected_error: str, currency_option: str = None, min_salary: str = PayGradeData.EMPTY_SALARY, max_salary: str = PayGradeData.EMPTY_SALARY):
        await self.open_add_currency_form()
        if currency_option:
            await self.select_dropdown_option(PayGradeField.CURRENCY, currency_option)
            await self.enter_salary_range(min_salary, max_salary)
        await self.actions.click_on_element(self.FORM_BUTTON, PayGradeField.CURRENCY, ButtonText.SAVE)
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, error_field, exact=False)
        await self.actions.click_on_element(self.FORM_BUTTON, PayGradeField.CURRENCY, ButtonText.CANCEL)

    async def verify_edit_currency_salary_negative(self, currency_label: str, existing_min: str = PayGradeData.MIN_SALARY_DEFAULT, min_salary: str = PayGradeData.MIN_SALARY_INVALID_HIGH, max_salary: str = PayGradeData.MAX_SALARY_INVALID_LOW, expected_error: str = ValidationMessage.MAX_SALARY_HIGHER):
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, currency_label, "last")
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, existing_min, PayGradeField.MINIMUM_SALARY)
        await self.enter_salary_range(min_salary, max_salary)
        await self.actions.click_on_element(self.FORM_BUTTON, PayGradeField.MINIMUM_SALARY, ButtonText.SAVE)
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, PayGradeField.MAXIMUM_SALARY, exact=False)
        await self.actions.click_on_element(self.FORM_BUTTON, PayGradeField.MINIMUM_SALARY, ButtonText.CANCEL)

    async def add_currency(self, currency_option: str = PayGradeData.CURRENCY_USD, min_salary: str = PayGradeData.MIN_SALARY_DEFAULT, max_salary: str = PayGradeData.MAX_SALARY_DEFAULT):
        logger.info(f"Adding currency '{currency_option}' ({min_salary} - {max_salary})")
        await self.open_add_currency_form()
        await self.select_dropdown_option(PayGradeField.CURRENCY, currency_option)
        await self.enter_salary_range(min_salary, max_salary)
        await self.actions.click_and_wait_for_api(self.FORM_BUTTON, ApiEndpoint.PAY_GRADE_CURRENCIES, PayGradeField.CURRENCY, ButtonText.SAVE, method="POST")
        await self.actions.waits.wait_for_element_hidden(self.DROPDOWN_BY_LABEL, PayGradeField.CURRENCY)

    async def edit_currency_salary(self, currency_label: str, new_min_salary: str, new_max_salary: str):
        logger.info(f"Updating currency '{currency_label}' -> ({new_min_salary} - {new_max_salary})")
        await self.actions.click_on_element(self.ROW_ACTION_BUTTON, currency_label, "last")
        await self.actions.waits.wait_for_element_visible(self.INPUT_BY_LABEL, PayGradeField.MINIMUM_SALARY)
        await self.enter_salary_range(new_min_salary, new_max_salary)
        await self.actions.click_and_wait_for_api(self.FORM_BUTTON, ApiEndpoint.PAY_GRADE_CURRENCIES, PayGradeField.MINIMUM_SALARY, ButtonText.SAVE, method="PUT")
        await self.actions.waits.wait_for_element_hidden(self.INPUT_BY_LABEL, PayGradeField.MINIMUM_SALARY)

    async def delete_currency(self, currency_label: str):
        await self.delete_row(currency_label, wait_table=False)
        await self.verify_row_hidden(currency_label)

    async def delete_multiple_currencies(self, currency_labels: list[str]):
        await self.delete_rows(currency_labels, wait_table=False)
        for label in currency_labels:
            await self.verify_row_hidden(label)

    async def verify_pay_grade_in_table(self, grade_name: str, expected_currency: str = None):
        await self.verify_row_visible(grade_name)
        if expected_currency:
            await self.asserts.assert_text(self.TABLE_ROW_BY_TEXT, expected_currency, grade_name, exact=False)

    async def delete_pay_grade(self, grade_name: str):
        if not grade_name:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_pay_grades()
        await self.delete_row(grade_name)

    async def delete_multiple_pay_grades(self, grade_names: list[str]):
        if not grade_names:
            return
        await self.actions.click_if_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.navigate_to_pay_grades()
        await self.delete_rows(grade_names)

    async def cleanup_pay_grades(self, grade_names: list[str]):
        await self.api_delete_by_values(ApiEndpoint.PAY_GRADES, "name", grade_names)
