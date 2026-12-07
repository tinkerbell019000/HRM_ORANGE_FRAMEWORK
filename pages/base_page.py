from playwright.async_api import Page
from utils.element_actions import ElementActions
from utils.asserts import Asserts


class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.actions = ElementActions(page)
        self.asserts = Asserts(page)
