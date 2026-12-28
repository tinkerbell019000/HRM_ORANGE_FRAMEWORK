import asyncio

from playwright.async_api import Page

from config.config import Config
from utils.asserts import Asserts
from utils.element_actions import ElementActions
from utils.test_data import AppRoute, ButtonText, ControlType, HttpStatus, ManagedRecord, ToastMessage, ValidationMessage


class BasePage:
    DASHBOARD_HEADER = "header h6:not(h6 + h6)"
    SECTION_HEADING = ":is(h5, h6):text-is('{}')"
    SIDE_MENU_ITEM = "aside span:text-is('{}')"
    TOP_NAV_TAB = "header nav li:has-text('{}')"
    TOP_NAV_OPTION = "header nav [role='menu'] a:text-is('{}')"
    BUTTON_BY_TEXT = "button:has-text('{}')"
    SUBMIT_BUTTON = "button[type='submit']"
    TOAST_MESSAGE = "[aria-live='assertive'] p:has-text('{}')"
    INPUT_BY_LABEL = "div:has(> label:text-is('{}')) + div input"
    TEXTAREA_BY_LABEL = "div:has(> label:text-is('{}')) + div textarea"
    DROPDOWN_BY_LABEL = "div:has(> label:text-is('{}')) + div > div"
    DROPDOWN_OPTION = "[role='option']:has-text('{}')"
    DROPDOWN_PLACEHOLDER = "[role='listbox'] > [role='option']:not([role='option'] + [role='option'])"
    AUTOCOMPLETE_OPTION = "[role='listbox'] > [role='option']:has(span)"
    CHECKBOX_BY_LABEL = "label:has-text('{}') input[type='checkbox'] + span"
    RADIO_BY_LABEL = "label:has-text('{}') input[type='radio'] + span"
    FIELD_ERROR_BY_LABEL = "div:has(> div > label:text-is('{}')) > div + span"
    TABLE_CONTAINER = "[role='table']"
    TABLE_SPINNER = "[role='table'] > div svg"
    TABLE_ROW_BY_TEXT = "[role='row']:has-text('{}')"
    ROW_CHECKBOX_BY_TEXT = "[role='row']:has-text('{}') input[type='checkbox'] + span"
    ROW_DELETE_BUTTON = "[role='row']:has-text('{}') [role='cell'] > div > button:not(button + button)"
    ROW_EDIT_BUTTON = "[role='row']:has-text('{}') [role='cell'] > div > button + button"
    COLUMN_HEADERS = "[role='columnheader']"
    COLUMN_CELLS = "[role='row'] > [role='cell']:not([role='cell'] + [role='cell']){}"
    COLUMN_SORT_TRIGGER = "[role='columnheader']:has-text('{}') i:not(ul i)"
    COLUMN_SORT_OPTION = "[role='columnheader']:has-text('{}') span:text-is('{}')"
    DELETE_MODAL = "[role='dialog'] [role='document']"
    MODAL_CLOSE_BUTTON = "[role='dialog'] [role='document'] > button"

    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)

    async def wait_for_page_ready(self, primary_selector: str, *args):
        await self.actions.waits.wait_for_element_visible(primary_selector, *args)

    async def wait_for_loader(self):
        try:
            await self.actions.waits.wait_for_element_visible(self.TABLE_CONTAINER)
        except Exception:
            await self.actions.reload_page()
            await self.actions.waits.wait_for_element_visible(self.TABLE_CONTAINER)

    async def verify_heading(self, expected_heading: str):
        await self.asserts.assert_visible(self.SECTION_HEADING, expected_heading)

    async def verify_toast(self, toast_text: str):
        await self.asserts.assert_visible(self.actions.find_locator(self.TOAST_MESSAGE, toast_text).last)

    async def navigate_to_route(self, route: str, wait_table: bool = True, reload: bool = False):
        if route not in self.page.url:
            await self.actions.open_website(await Config.url(route))
            await self.asserts.assert_url(route, exact=False)
            if wait_table:
                await self.wait_for_loader()
        elif reload:
            await self.actions.reload_page()
            if wait_table:
                await self.wait_for_loader()

    async def reload_route(self, route: str, wait_table: bool = True):
        await self.navigate_to_route(route, wait_table=wait_table, reload=True)

    async def click_side_menu(self, menu_name: str, wait_table: bool = True):
        await self.actions.waits.wait_for_element_visible(self.SIDE_MENU_ITEM, menu_name)
        await self.actions.click_on_element(self.SIDE_MENU_ITEM, menu_name)
        if wait_table:
            await self.wait_for_loader()

    async def navigate_top_menu(self, tab_name: str, option_name: str | None = None):
        await self.actions.click_on_element(self.TOP_NAV_TAB, tab_name)
        if option_name:
            await self.actions.click_on_element(self.TOP_NAV_OPTION, option_name)
        await self.wait_for_loader()

    async def verify_routes_status(self, *routes: str, max_status: int = HttpStatus.BAD_REQUEST):
        targets = list(dict.fromkeys(routes))
        responses = await asyncio.gather(*(self.api_request("get", route) for route in targets))
        broken = [f"{route} -> {res.status} ({res.url})" for route, res in zip(targets, responses) if res.status >= max_status or (route != AppRoute.LOGIN and AppRoute.LOGIN in res.url)]
        assert not broken, f"Broken or unauthorized routes detected: {broken}"

    async def click_button(self, button_text: str | None = None):
        try:
            await (self.actions.click_on_element(self.BUTTON_BY_TEXT, button_text) if button_text else self.actions.click_on_element(self.SUBMIT_BUTTON))
            if button_text == ButtonText.CANCEL:
                await self.wait_for_loader()
        except Exception:
            if button_text != ButtonText.CANCEL:
                raise
            await self.actions.open_website(await Config.url(AppRoute.ADMIN_USERS if "admin" in self.page.url else AppRoute.DASHBOARD))

    async def open_add_record(self, ready_selector: str, ready_label: str):
        add_btn = await self.actions.waits.wait_for_element_visible(self.BUTTON_BY_TEXT, ButtonText.ADD)
        await add_btn.scroll_into_view_if_needed()
        await add_btn.click()
        await self.wait_for_page_ready(ready_selector, ready_label)

    async def set_control(self, control_type: str, label: str, value: str | None = None):
        simple_selectors = {ControlType.TEXT: (self.actions.enter_text, self.INPUT_BY_LABEL, value or ""), ControlType.TEXTAREA: (self.actions.enter_text, self.TEXTAREA_BY_LABEL, value or ""), ControlType.CHECKBOX: (self.actions.click_on_element, self.CHECKBOX_BY_LABEL, None), ControlType.RADIO: (self.actions.click_on_element, self.RADIO_BY_LABEL, None)}
        if action_spec := simple_selectors.get(control_type):
            action, selector, text = action_spec
            await (action(selector, text, label) if text is not None else action(selector, label))
            return
        if control_type == ControlType.DROPDOWN:
            await self.actions.click_on_element(self.DROPDOWN_BY_LABEL, label)
            option_selector = self.DROPDOWN_OPTION if value else self.DROPDOWN_PLACEHOLDER
            option_args = (value,) if value else ()
            await self.actions.waits.wait_for_element_visible(option_selector, *option_args)
            await self.actions.click_on_element(option_selector, *option_args)
            return
        await self.actions.enter_text(self.INPUT_BY_LABEL, value or "", label)
        option = self.actions.find_locator(self.AUTOCOMPLETE_OPTION).first
        await self.actions.waits.wait_for_element_visible(option)
        await self.actions.click_on_element(option)

    async def fill_controls(self, controls: list[tuple[str, str, str | None]]):
        for control_type, label, value in controls:
            await self.set_control(control_type, label, value)

    async def verify_control_negative(self, control_type: str, label: str, invalid_value: str | None = None, expected_error: str = ValidationMessage.REQUIRED):
        await self.set_control(control_type, label, invalid_value)
        await self.click_button()
        await self.asserts.assert_text(self.FIELD_ERROR_BY_LABEL, expected_error, label, exact=False)

    async def verify_form_negative(self, route: str, ready_selector: str, ready_label: str, control_type: str, field_label: str, invalid_value: str | None = None, expected_error: str = ValidationMessage.REQUIRED, edit_value: str | None = None, edit_label: str | None = None, pre_action=None, before_submit=None):
        if not edit_value:
            await self.navigate_to_route(route)
        await (self.open_edit_record(edit_value, edit_label or field_label, pre_action=pre_action) if edit_value else self.open_add_record(ready_selector, ready_label))
        try:
            if before_submit:
                await before_submit()
            await self.verify_control_negative(control_type, field_label, invalid_value, expected_error)
        finally:
            if route not in self.page.url:
                await self.click_button(ButtonText.CANCEL)

    async def create_record(self, ready_selector: str, ready_label: str, controls: list[tuple[str, str, str | None]], api_endpoint: str | None = None, post_fill=None):
        await self.open_add_record(ready_selector, ready_label)
        await self.fill_controls(controls)
        if post_fill:
            await post_fill()
        await (self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, api_endpoint, method="POST") if api_endpoint else self.click_button())
        await self.verify_toast(ToastMessage.SAVED)
        await self.wait_for_loader()

    async def edit_and_verify_record(self, target: ManagedRecord, new_name: str, field_label: str, api_endpoint: str, controls: list[tuple[str, str, str | None]], pre_action=None, post_fill=None) -> str:
        await self.open_edit_record(target.name, field_label, pre_action=pre_action)
        await self.fill_controls(controls)
        if post_fill:
            await post_fill()
        await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, api_endpoint, method="PUT")
        await self.verify_toast(ToastMessage.UPDATED)
        await self.wait_for_loader()
        await target.rename(new_name)
        await self.verify_row_state(new_name, pre_action=pre_action)
        return new_name

    async def _prepare_row(self, row_text: str, pre_action=None):
        if pre_action:
            await pre_action(row_text)
        await self.actions.waits.wait_for_element_visible(self.TABLE_ROW_BY_TEXT, row_text)

    async def _open_delete_modal(self, row_text: str, pre_action=None):
        await self._prepare_row(row_text, pre_action)
        await self.actions.waits.wait_for_element_visible(self.ROW_DELETE_BUTTON, row_text)
        await self.actions.click_on_element(self.ROW_DELETE_BUTTON, row_text)

    async def apply_table_filter(self, api_endpoint: str, filters: list[tuple[str, str, str | None]] | None = None):
        if filters:
            await self.fill_controls(filters)
            for control_type, label, value in filters:
                if control_type == ControlType.TEXT:
                    await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, value or "", label)
            await self.actions.click_and_wait_for_api(self.SUBMIT_BUTTON, api_endpoint, method="GET")
        else:
            await self.actions.click_and_wait_for_api(self.BUTTON_BY_TEXT, api_endpoint, ButtonText.RESET, method="GET")
        await self.wait_for_loader()

    async def verify_row_state(self, row_text: str, visible: bool = True, pre_action=None):
        if pre_action:
            await pre_action(row_text)
        check = self.asserts.assert_visible if visible else self.asserts.assert_not_visible
        await check(self.TABLE_ROW_BY_TEXT, row_text)

    async def open_edit_record(self, row_text: str, field_label: str, pre_action=None):
        await self._prepare_row(row_text, pre_action)
        await self.actions.click_on_element(self.ROW_EDIT_BUTTON, row_text)
        await self.actions.waits.wait_for_input_populated(self.INPUT_BY_LABEL, row_text, field_label)

    async def cancel_delete_row(self, row_text: str, pre_action=None):
        await self._open_delete_modal(row_text, pre_action)
        await self.click_button(ButtonText.CANCEL_DELETE)
        await self.actions.waits.wait_for_element_hidden(self.DELETE_MODAL)
        await self.verify_row_state(row_text, visible=True)

    async def verify_delete_modal_and_close_with_x(self, row_text: str, pre_action=None):
        await self._open_delete_modal(row_text, pre_action)
        await self.asserts.assert_visible(self.BUTTON_BY_TEXT, ButtonText.CONFIRM_DELETE)
        await self.actions.click_on_element(self.MODAL_CLOSE_BUTTON)
        await self.actions.waits.wait_for_element_hidden(self.DELETE_MODAL)
        await self.verify_row_state(row_text, visible=True)

    async def delete_from_table(self, row_text: str, *extra_rows: str, wait_table: bool = True):
        if extra_rows:
            for text in (row_text, *extra_rows):
                await self._prepare_row(text)
                await self.actions.click_on_element(self.ROW_CHECKBOX_BY_TEXT, text)
            await self.click_button(ButtonText.DELETE_SELECTED)
        else:
            await self._open_delete_modal(row_text)
        await self.click_button(ButtonText.CONFIRM_DELETE)
        await self.verify_toast(ToastMessage.DELETED)
        await (self.wait_for_loader() if wait_table else self.verify_row_state(row_text, visible=False))

    async def api_request(self, method: str, endpoint: str, **kwargs):
        url = endpoint if endpoint.startswith("http") else await Config.url(endpoint)
        kwargs.setdefault("timeout", 45000)
        for attempt in range(2):
            try:
                return await getattr(self.page.request, method)(url, **kwargs)
            except Exception:
                if attempt == 1:
                    raise

    async def create_record_via_api(self, api_endpoint: str, payload: dict, record_name: str) -> ManagedRecord:
        res = await self.api_request("post", api_endpoint, data=payload)
        assert res.ok, f"Failed to seed record via API ({api_endpoint}): {res.status} {await res.text()}"
        return ManagedRecord(record_name, (await res.json()).get("data", {}).get("id"))

    async def delete_by_ids(self, api_endpoint: str, *record_ids: int | None):
        if ids := [rid for rid in record_ids if rid is not None]:
            await self.api_request("delete", api_endpoint, data={"ids": ids})

    async def delete_via_api(self, api_endpoint: str, field_key: str, *values: str):
        targets = set(filter(None, values))
        res = await self.api_request("get", f"{api_endpoint}?limit=50") if targets else None
        records = (await res.json()).get("data", []) if res and res.ok else []
        await self.delete_by_ids(api_endpoint, *(r["id"] for r in records if r.get(field_key) in targets))

    async def verify_sorted_column(self, column_name: str, sort_order: str, api_endpoint: str, expected_subset: list[str] | None = None):
        await self.actions.click_on_element(self.COLUMN_SORT_TRIGGER, column_name)
        await self.actions.click_and_wait_for_api(self.COLUMN_SORT_OPTION, api_endpoint, column_name, sort_order, method="GET")
        await self.actions.waits.wait_for_element_hidden(self.TABLE_SPINNER)
        await self.actions.waits.wait_for_element_visible(f"{self.COLUMN_HEADERS}:first-child")
        headers = [header.strip() for header in await self.actions.get_all_texts(self.COLUMN_HEADERS)]
        col_index = next((idx for idx, header in enumerate(headers) if column_name in header), None)
        assert col_index is not None, f"Column '{column_name}' not found in headers: {headers}"
        cells = [text.strip() for text in await self.actions.get_all_texts(self.COLUMN_CELLS, " + [role='cell']" * col_index) if text.strip()]
        if expected_subset:
            cells = [val for val in cells if val in expected_subset]
        await self.asserts.assert_list_sorted(cells, sort_order, context=f"{column_name} column")
