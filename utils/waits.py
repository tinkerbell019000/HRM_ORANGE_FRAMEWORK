from typing import Union

from playwright.async_api import Locator, Page, expect

from config.config import Config
from utils.logger import get_logger

logger = get_logger(__name__)
Selector = Union[str, Locator]


class Waits:
    DEFAULT_WAIT_UNTIL = "domcontentloaded"

    def __init__(self, page: Page, default_timeout: float = Config.DEFAULT_TIMEOUT):
        self.page = page
        self.default_timeout = default_timeout

    async def to_locator(self, selector: Selector, *args) -> Locator:
        if isinstance(selector, str):
            return self.page.locator(selector.format(*args) if args else selector)
        return selector

    async def wait_for_element_visible(self, selector: Selector, *args, timeout: float = None) -> Locator:
        locator = await self.to_locator(selector, *args)
        (await get_logger(__name__)).info(f"Waiting for element visible: {selector}")
        await locator.wait_for(state="visible", timeout=timeout or self.default_timeout)
        return locator

    async def wait_for_element_hidden(self, selector: Selector, *args, timeout: float = None):
        locator = (await self.to_locator(selector, *args)).first
        (await get_logger(__name__)).info(f"Waiting for element hidden: {selector}")
        await locator.wait_for(state="hidden", timeout=timeout or self.default_timeout)

    async def wait_for_input_populated(self, selector: Selector, expected_value: str, *args, timeout: float = None):
        locator = await self.to_locator(selector, *args)
        (await get_logger(__name__)).info(f"Waiting for input {selector} to have value: {expected_value}")
        await expect(locator).to_have_value(expected_value, timeout=timeout or self.default_timeout)

    async def wait_for_dom_loaded(self, timeout: float = None):
        (await get_logger(__name__)).info("Waiting for DOM content loaded")
        await self.page.wait_for_load_state(self.DEFAULT_WAIT_UNTIL, timeout=timeout or self.default_timeout)
