from playwright.async_api import Page
from utils.element_actions import ElementActions
from utils.asserts import Asserts
from utils.test_data import ButtonText

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)
        self.DASHBOARD_HEADER = "header h6:first-of-type"
        self.SIDE_MENU_ITEM = "aside span:text-is('{}')"
        self.BUTTON_BY_TEXT = "button:text-is('{}')"
        self.SUBMIT_BUTTON = "button[type='submit']"
        self.TOAST_MESSAGE = "[aria-live='assertive'] p:has-text('{}')"
        self.TABLE_BODY = "[role='table'] [role='rowgroup']:has([role='cell'])"
        self.TABLE_STATUS_TEXT = "span:has-text('{}')"
        self.COLUMN_HEADERS = "[role='columnheader']"
        self.COLUMN_CELLS = "[role='row'] > [role='cell']:first-child{}"
        self._init_locators()

    def _init_locators(self):
        pass

    async def wait_for_page_ready(self, primary_selector: str, *args):
        await self.page.wait_for_load_state("domcontentloaded")
        await self.actions.waits.wait_for_element_visible(primary_selector, *args)

    async def wait_for_loader(self, status_text: str = "Record"):
        await self.wait_for_page_ready(self.TABLE_STATUS_TEXT, status_text)
        await self.actions.waits.wait_for_first_element_visible(self.COLUMN_HEADERS)

    async def click_side_menu(self, menu_name: str):
        await self.actions.click_on_element(self.SIDE_MENU_ITEM, menu_name)

    async def click_button(self, button_text: str):
        await self.actions.click_on_element(self.BUTTON_BY_TEXT, button_text)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.click_button(ButtonText.CANCEL)

    async def get_column_cells(self, column_name: str) -> list[str]:
        headers = [header.strip() for header in await self.actions.get_all_texts(self.COLUMN_HEADERS)]
        col_index = next(idx for idx, header in enumerate(headers) if column_name in header)
        col_offset = " + [role='cell']" * col_index
        raw_values = await self.actions.get_all_texts(self.COLUMN_CELLS, col_offset)
        return [text.strip() for text in raw_values if text.strip()]
