import re
from typing import Union, Pattern
from playwright.async_api import Page, Locator, expect
from config.config import Config
from utils.logger import get_logger

logger = get_logger(__name__)
Selector = Union[str, Locator]


class Asserts:
    def __init__(self, page: Page, timeout: float = Config.DEFAULT_TIMEOUT):
        self.page = page
        self.timeout = timeout

    def get_locator(self, selector: Selector, *args) -> Locator:
        if isinstance(selector, str):
            return self.page.locator(selector.format(*args) if args else selector)
        return selector

    async def _verify(self, action_desc: str, assertion, timeout: float = None):
        logger.info(action_desc)
        await assertion(timeout=timeout or self.timeout)

    async def assert_visible(self, selector: Selector, *args, timeout: float = None):
        loc = self.get_locator(selector, *args)
        await self._verify(f"Asserting visible: {selector}", expect(loc).to_be_visible, timeout)

    async def assert_not_visible(self, selector: Selector, *args, timeout: float = None):
        loc = self.get_locator(selector, *args)
        await self._verify(f"Asserting not visible: {selector}", expect(loc).to_be_hidden, timeout)

    async def assert_text(self,selector: Selector,expected: Union[str, Pattern[str]],*args,exact: bool = True,timeout: float = None,):
        loc = self.get_locator(selector, *args)
        check = expect(loc).to_have_text if exact else expect(loc).to_contain_text
        await self._verify(f"Asserting text '{expected}' in {selector}", lambda **kw: check(expected, **kw), timeout)

    async def assert_url(self, expected: Union[str, Pattern[str]], exact: bool = True, timeout: float = None):
        target = expected if exact else re.compile(f".*{re.escape(str(expected))}.*")
        await self._verify(f"Asserting URL matches '{expected}'", lambda **kw: expect(self.page).to_have_url(target, **kw), timeout)

    async def assert_list_sorted(self, actual: list[str], order: str, context: str = "List"):
        is_descending = order.lower() == "descending"
        expected = sorted(actual, key=str.lower, reverse=is_descending)
        logger.info(f"Asserting {context} is sorted in {order} order")
        assert actual == expected, f"{context} ({order}) mismatch -> Expected: {expected}, Actual: {actual}"


    async def assert_not_visible(self, selector: Selector, *args, timeout: float = None):
        loc = self.get_locator(selector, *args)
        await self._verify(f"Asserting not visible: {selector}", expect(loc).to_be_hidden, timeout)

