from playwright.async_api import Page
from utils.element_actions import ElementActions
from utils.asserts import Asserts

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)

        self.SIDE_MENU_ITEM = "//aside//span[normalize-space()='{}']"
        self.BUTTON_BY_TEXT = "//button[normalize-space()='{}']"
        self.SUBMIT_BUTTON = "button[type='submit']"
        self.TOAST_MESSAGE = "//div[@aria-live='assertive']//p[contains(.,'{}')]"
        self.TABLE_BODY = "//div[@role='table']//div[@role='rowgroup'][.//div[@role='cell']]"
        self.TABLE_STATUS_TEXT = "//div[@role='table']/preceding::span[contains(.,'{}')]"

    async def click_side_menu(self, menu_name: str):
        await self.actions.click_on_element(self.SIDE_MENU_ITEM, menu_name)

    async def wait_for_loader(self, status_text: str = "Record"):
            await self.page.wait_for_load_state("domcontentloaded")
            await self.actions.waits.wait_for_element_visible(self.TABLE_STATUS_TEXT, status_text)

    async def click_button(self, button_text: str):
        await self.actions.click_on_element(self.BUTTON_BY_TEXT, button_text)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.click_button("Cancel")
