import asyncio

from playwright.async_api import Page

from config.config import Config
from utils.asserts import Asserts
from utils.element_actions import ElementActions
from utils.test_data import AppRoute, ButtonText, HttpStatus, ToastMessage, ValidationMessage


class BasePage:
    DASHBOARD_HEADER = "header h6:not(h6 + h6)"
    SIDE_MENU_ITEM = "aside span:text-is('{}')"
    BUTTON_BY_TEXT = "button:text-is('{}')"
    PAGE_LINKS = "a[href]"
    SUBMIT_BUTTON = "button[type='submit']"
    TOAST_MESSAGE = "[aria-live='assertive'] p:has-text('{}')"
    INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input"
    DROPDOWN_BY_LABEL = "div:has(> label:text-is('{}')) + div > div"
    DROPDOWN_OPTION = "[role='option']:has-text('{}')"
    DROPDOWN_PLACEHOLDER = "[role='listbox'] > [role='option']:not([role='option'] + [role='option'])"
    FIELD_ERROR_BY_LABEL = "div:has(> div > label:text-is('{}')) > span"
    TABLE_CONTAINER = "[role='table']"
    TABLE_ROW_BY_TEXT = "[role='row']:has-text('{}')"
    ROW_CHECKBOX_BY_TEXT = "[role='row']:has-text('{}') input[type='checkbox'] + span"
    ROW_DELETE_BUTTON = "[role='row']:has-text('{}') [role='cell'] > div > button:not(button + button)"
    ROW_EDIT_BUTTON = "[role='row']:has-text('{}') [role='cell'] > div > button + button"
    COLUMN_HEADERS = "[role='columnheader']"
    COLUMN_CELLS = "[role='row'] > [role='cell']:not([role='cell'] + [role='cell']){}"
    COLUMN_SORT_TRIGGER = "[role='columnheader']:has-text('{}') i:not(ul i)"
    COLUMN_SORT_OPTION = "[role='columnheader']:has-text('{}') span:text-is('{}')"

    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)

    async def wait_for_page_ready(self, primary_selector: str, *args):
        await self.actions.waits.wait_for_element_visible(primary_selector, *args)

    async def wait_for_loader(self):
        await self.actions.waits.wait_for_element_visible(self.TABLE_CONTAINER)

    async def navigate_to_route(self, route: str):
        if route not in self.page.url:
            await self.actions.open_website(Config.url(route))
            await self.asserts.assert_url(route, exact=False)
        await self.wait_for_loader()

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

    async def verify_routes_status(self, *routes: str, max_status: int = HttpStatus.BAD_REQUEST):
        targets = list(dict.fromkeys(routes))
        urls = [route if route.startswith("http") else Config.url(route) for route in targets]
        responses = await asyncio.gather(*(self.page.request.get(url) for url in urls))
        broken = [f"{route} -> {res.status} ({res.url})" for route, res in zip(targets, responses) if res.status >= max_status or (route != AppRoute.LOGIN and AppRoute.LOGIN in res.url)]
        assert not broken, f"Broken or unauthorized routes detected: {broken}"

    async def click_button(self, button_text: str):
        await self.actions.click_on_element(self.BUTTON_BY_TEXT, button_text)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.click_button(ButtonText.CANCEL)
        await self.wait_for_loader()

    async def enter_field_by_label(self, label: str, value: str):
        await self.actions.enter_text(self.INPUT_BY_LABEL, value, label)

    async def select_dropdown_option(self, label: str, option: str):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
        await self.actions.click_on_element(self.DROPDOWN_OPTION, option)

    async def verify_field_negative(self, field_label: str, invalid_value: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.enter_field_by_label(field_label, invalid_value)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, field_label, exact=False)

    async def verify_dropdown_negative(self, dropdown_label: str, expected_error: str = ValidationMessage.REQUIRED):
        await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, dropdown_label)
        await self.actions.click_on_element(self.DROPDOWN_PLACEHOLDER)
        await self.click_submit()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, dropdown_label, exact=False)

    async def verify_row_visible(self, row_text: str, pre_action=None):
        if pre_action:
            await pre_action(row_text)
        await self.asserts.assert_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def verify_row_hidden(self, row_text: str):
        await self.asserts.assert_not_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def open_edit_record(self, row_text: str, field_label: str, pre_action=None):
        if pre_action:
            await pre_action(row_text)
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, row_text)
        await self.actions.click_on_element(self.ROW_EDIT_BUTTON, row_text)
        await self.actions.waits.wait_for_element_hidden(self.TABLE_CONTAINER)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, row_text, field_label)

    async def cancel_delete_row(self, row_text: str, pre_action=None):
        if pre_action:
            await pre_action(row_text)
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, row_text)
        await self.actions.click_on_element(self.ROW_DELETE_BUTTON, row_text)
        await self.click_button(ButtonText.CANCEL_DELETE)
        await self.verify_row_visible(row_text)

    async def delete_from_table(self, row_text: str, *extra_rows: str, wait_table: bool = True):
        if extra_rows:
            for text in (row_text, *extra_rows):
                await self.actions.click_on_element(self.ROW_CHECKBOX_BY_TEXT, text)
            await self.click_button(ButtonText.DELETE_SELECTED)
        else:
            await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, row_text)
            await self.actions.click_on_element(self.ROW_DELETE_BUTTON, row_text)
        await self.click_button(ButtonText.CONFIRM_DELETE)
        await self.asserts.assert_visible(self.TOAST_MESSAGE, ToastMessage.DELETED)
        await (self.wait_for_loader() if wait_table else self.verify_row_hidden(row_text))

    async def delete_via_api(self, api_endpoint: str, field_key: str, *values: str):
        targets = set(filter(None, values))
        res = await self.page.request.get(Config.url(f"{api_endpoint}?limit=200")) if targets else None
        records = (await res.json()).get("data", []) if res and res.ok else []
        if ids := [r["id"] for r in records if r.get(field_key) in targets]:
            await self.page.request.delete(Config.url(api_endpoint), data={"ids": ids})

    async def get_column_cells(self, column_name: str) -> list[str]:
        headers = [header.strip() for header in await self.actions.get_all_texts(self.COLUMN_HEADERS)]
        col_index = next(idx for idx, header in enumerate(headers) if column_name in header)
        col_offset = " + [role='cell']" * col_index
        raw_values = await self.actions.get_all_texts(self.COLUMN_CELLS, col_offset)
        return [text.strip() for text in raw_values if text.strip()]

    async def verify_sorted_column(self, column_name: str, sort_order: str, api_endpoint: str):
        await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, column_name)
        await self.actions.click_and_wait_for_api(self.COLUMN_SORT_OPTION, api_endpoint, column_name, sort_order, method="GET")
        await self.wait_for_loader()
        cell_values = await self.get_column_cells(column_name)
        await self.asserts.assert_list_sorted(cell_values, sort_order, context=f"{column_name} column")
