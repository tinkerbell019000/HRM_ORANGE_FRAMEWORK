from playwright.async_api import Page

from config.config import Config
from utils.asserts import Asserts
from utils.element_actions import ElementActions
from utils.test_data import ButtonText, ValidationMessage


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)
        self.DASHBOARD_HEADER = "header h6:first-of-type"
        self.SECTION_HEADER = "h6:text-is('{}')"
        self.SIDE_MENU_ITEM = "aside span:text-is('{}')"
        self.BUTTON_BY_TEXT = "button:text-is('{}')"
        self.SUBMIT_BUTTON = "button[type='submit']"
        self.TOAST_MESSAGE = "[aria-live='assertive'] p:has-text('{}')"
        self.INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input"
        self.FIELD_ERROR_BY_LABEL = "div:has(> label:text-is('{}')) ~ span"
        self.TABLE_BODY = "[role='table'] [role='rowgroup']:has([role='cell'])"
        self.TABLE_STATUS_TEXT = "span:has-text('{}')"
        self.TABLE_ROW_BY_TEXT = "[role='row']:has-text('{}')"
        self.ROW_CHECKBOX_BY_TEXT = "[role='row']:has-text('{}') input[type='checkbox'] + span"
        self.ROW_ACTION_BUTTON = "[role='row']:has-text('{}') button:{}-of-type"
        self.COLUMN_HEADERS = "[role='columnheader']"
        self.COLUMN_CELLS = "[role='row'] > [role='cell']:first-child{}"
        self.COLUMN_SORT_TRIGGER = "[role='columnheader']:has-text('{}') i:not(ul i)"
        self.COLUMN_SORT_OPTION = "[role='columnheader']:has-text('{}') span:text-is('{}')"
        self._init_locators()

    def _init_locators(self):
        pass

    async def wait_for_page_ready(self, primary_selector: str, *args):
        await self.page.wait_for_load_state("domcontentloaded")
        await self.actions.waits.wait_for_element_visible(primary_selector, *args)

    async def wait_for_loader(self, status_text: str = "Found"):
        await self.actions.waits.wait_for_element_visible(self.TABLE_STATUS_TEXT, status_text)
        await self.actions.waits.wait_for_first_element_visible(self.COLUMN_HEADERS)

    async def wait_for_table_page_ready(self):
        await self.wait_for_loader()
        await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)

    async def navigate_to_route(self, route: str):
        if route not in self.page.url:
            await self.actions.open_website(Config.url(route))
            await self.asserts.assert_url(route, exact=False)
            await self.wait_for_table_page_ready()
            return
        if not await self.actions.is_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD):
            await self.wait_for_table_page_ready()

    async def click_side_menu(self, menu_name: str):
        await self.actions.click_on_element(self.SIDE_MENU_ITEM, menu_name)

    async def click_button(self, button_text: str):
        await self.actions.click_on_element(self.BUTTON_BY_TEXT, button_text)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.click_button(ButtonText.CANCEL)

    async def enter_field_by_label(self, label: str, value: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, value, label)

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
        await self.actions.click_on_element(self.DROPDOWN_OPTION, option)

    async def verify_field_negative(self, field_label: str, invalid_value: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.enter_field_by_label(field_label, invalid_value)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_row_visible(self, row_text: str):
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def verify_row_hidden(self, row_text: str):
        await self.asserts.assert_not_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def cancel_delete_row(self, row_text: str, delete_selector: str = None, *delete_args):
        target_selector = delete_selector or self.ROW_ACTION_BUTTON
        target_args = delete_args if delete_selector else (row_text, "first")
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, row_text)
        await self.actions.click_on_element(target_selector, *target_args)
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.CANCEL_DELETE)
        await self.click_button(ButtonText.CANCEL_DELETE)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def get_column_cells(self, column_name: str) -> list[str]:
        headers = [header.strip() for header in await self.actions.get_all_texts(self.COLUMN_HEADERS)]
        col_index = next(idx for idx, header in enumerate(headers) if column_name in header)
        col_offset = " + [role='cell']" * col_index
        raw_values = await self.actions.get_all_texts(self.COLUMN_CELLS, col_offset)
        return [text.strip() for text in raw_values if text.strip()]

    async def verify_sorted_column(self, column_name: str, sort_order: str, api_endpoint: str):
        await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, column_name)
        async with self.page.expect_response(lambda res: api_endpoint in res.url and res.status == 200):
            await self.actions.click_on_element(self.COLUMN_SORT_OPTION, column_name, sort_order)
        await self.wait_for_loader()
        cell_values = await self.get_column_cells(column_name)
        await self.asserts.assert_list_sorted(cell_values, sort_order, context=f"{column_name} column")
