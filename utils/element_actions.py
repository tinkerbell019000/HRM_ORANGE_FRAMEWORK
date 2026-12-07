from typing import Union
from playwright.async_api import Page, Locator
from utils.waits import Waits
from utils.logger import get_logger

logger = get_logger(__name__)


class ElementActions:
    def __init__(self, page: Page):
        self.page = page
        self.waits = Waits(page)

    def get_locator(self, selector: Union[str, Locator], *args) -> Locator:
        if isinstance(selector, str):
            formatted = selector.format(*args) if args else selector
            return self.page.locator(formatted)
        return selector

    def get_dynamic_locator(self, selector_template: str, *args) -> str:
        return selector_template.format(*args)

    async def navigate(self, url: str):
        logger.info(f"Navigating to URL: {url}")
        await self.page.goto(url, wait_until="domcontentloaded")


    async def wait_and_click(self, selector: Union[str, Locator]):
        locator = await self.waits.wait_for_element_clickable(selector)
        logger.info(f"Clicking element: {selector}")
        await locator.click()

    async def click_dynamic(self, selector_template: str, *args):
        selector = self.get_dynamic_locator(selector_template, *args)
        await self.wait_and_click(selector)

    async def wait_and_fill(self, selector: Union[str, Locator], value: str):
        locator = await self.waits.wait_for_element_visible(selector)
        logger.info(f"Filling element: {selector}")
        await locator.fill(value)
