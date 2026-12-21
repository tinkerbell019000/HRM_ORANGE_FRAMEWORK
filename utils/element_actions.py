from playwright.async_api import Locator, Page

from utils.waits import Selector, Waits


class ElementActions:
    def __init__(self, page: Page):
        self.page = page
        self.waits = Waits(page)

    async def open_website(self, url: str):
        await self.page.goto(url, wait_until="domcontentloaded")

    def find_locator(self, selector: Selector, *args) -> Locator:
        return self.waits.to_locator(selector, *args)

    async def is_element_visible(self, selector: Selector, *args) -> bool:
        return await self.find_locator(selector, *args).is_visible()

    async def click_if_visible(self, selector: Selector, *args) -> bool:
        if await self.is_element_visible(selector, *args):
            await self.click_on_element(selector, *args)
            return True
        return False

    async def click_on_element(self, selector: Selector, *args):
        await self.find_locator(selector, *args).click()

    async def click_and_wait_for_api(self, selector: Selector, api_endpoint: str, *args, method: str = None, status: int = 200):
        def _matches(res):
            return api_endpoint in res.url and res.status == status and (not method or res.request.method == method)

        async with self.page.expect_response(_matches):
            await self.click_on_element(selector, *args)

    async def enter_text(self, selector: Selector, text: str, *args):
        await self.find_locator(selector, *args).fill(text)

    async def get_all_texts(self, selector: Selector, *args) -> list[str]:
        return await self.find_locator(selector, *args).all_inner_texts()
