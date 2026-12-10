from typing import Union
from playwright.async_api import Page, Locator, expect
from config.config import Config
from utils.logger import get_logger

logger = get_logger(__name__)
Selector = Union[str, Locator]


class Waits:
    def __init__(self, page: Page, default_timeout: float = Config.DEFAULT_TIMEOUT):
        self.page = page
        self.default_timeout = default_timeout

    def _to_locator(self, selector: Selector) -> Locator:
        return self.page.locator(selector) if isinstance(selector, str) else selector

    async def wait_for_element_visible(self, selector: Selector, timeout: float = None) -> Locator:
        locator = self._to_locator(selector)
        logger.info(f"Waiting for element visible: {selector}")
        await locator.wait_for(state="visible", timeout=timeout or self.default_timeout)
        return locator

    async def wait_for_element_hidden(self, selector: Selector, timeout: float = None):
        locator = self._to_locator(selector)
        logger.info(f"Waiting for element hidden: {selector}")
        await locator.wait_for(state="hidden", timeout=timeout or self.default_timeout)

    async def wait_for_input_populated(self, selector: Selector, expected_value: str, timeout: float = None):
        locator = self._to_locator(selector)
        logger.info(f"Waiting for input {selector} to have value: {expected_value}")
        await expect(locator).to_have_value(expected_value, timeout=timeout or self.default_timeout)
