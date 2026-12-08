from typing import Union
from playwright.async_api import Page, Locator
from config.config import Config
from utils.logger import get_logger

logger = get_logger(__name__)


class Waits:
    def __init__(self, page: Page, default_timeout: float = Config.DEFAULT_TIMEOUT):
        self.page = page
        self.default_timeout = default_timeout

    def _to_locator(self, selector: Union[str, Locator]) -> Locator:
        return self.page.locator(selector) if isinstance(selector, str) else selector

    async def wait_for_element_visible(self, selector: Union[str, Locator], timeout: float = None) -> Locator:
        locator = self._to_locator(selector)
        logger.info(f"Waiting for element visible: {selector}")
        await locator.wait_for(state="visible", timeout=timeout or self.default_timeout)
        return locator

    async def wait_for_element_clickable(self, selector: Union[str, Locator], timeout: float = None) -> Locator:
        locator = await self.wait_for_element_visible(selector, timeout=timeout)
        logger.info(f"Waiting for element clickable: {selector}")
        await locator.wait_for(state="attached", timeout=timeout or self.default_timeout)
        return locator

    async def wait_for_network_idle(self, timeout: float = None):
        logger.info("Waiting for network idle")
        await self.page.wait_for_load_state("networkidle", timeout=timeout or self.default_timeout)

