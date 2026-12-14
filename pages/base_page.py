from playwright.async_api import Page
from utils.element_actions import ElementActions
from utils.asserts import Asserts
from utils.test_data import ButtonText

class BasePage:
    ADD_BUTTON = "//button[normalize-space()='Add']"
    SUBMIT_BUTTON = "button[type='submit']"
    CANCEL_BUTTON = "//button[normalize-space()='Cancel']"
    DELETE_SELECTED_BUTTON = "//button[normalize-space()='Delete Selected']"
    CONFIRM_DELETE_BUTTON = "//button[normalize-space()='Yes, Delete']"
    CANCEL_DELETE_BUTTON = "//button[normalize-space()='No, Cancel']"
    TOAST_MESSAGE = "//p[contains(@class,'oxd-text--toast-message') and contains(.,'{}')]"
    LOADING_SPINNER = "div.oxd-loading-spinner"
    TABLE_BODY = "div.oxd-table-body"

    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)

    def _locator(self, template: str, *args) -> str:
        return template.format(*args)

    async def wait_for_loader(self):
        await self.actions.waits.wait_for_element_hidden(self.LOADING_SPINNER)

    async def click_submit(self):
        await self.actions.click_on_element(self.SUBMIT_BUTTON)

    async def click_cancel(self):
        await self.actions.click_on_element(self.CANCEL_BUTTON)
