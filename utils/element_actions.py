import json
import os
import random
import string

from playwright.async_api import Locator, Page

from utils.logger import get_logger
from utils.waits import Selector, Waits

logger = get_logger(__name__)


class ElementActions:
    def __init__(self, page: Page):
        self.page = page
        self.waits = Waits(page)

    async def open_website(self, url: str):
        try:
            await self.page.goto(url, wait_until="domcontentloaded")
        except Exception as exc:
            if "interrupted by another navigation" not in str(exc):
                logger.warning(f"Retrying navigation to {url} after: {exc}")
                await self.page.goto(url, wait_until="domcontentloaded")

    async def is_element_visible(self, selector: Selector, *args) -> bool:
        return await self.find_locator(selector, *args).is_visible()

    async def click_if_visible(self, selector: Selector, *args) -> bool:
        if await self.is_element_visible(selector, *args):
            await self.click_on_element(selector, *args)
            return True
        return False

    def find_locator(self, selector: Selector, *args) -> Locator:
        return self.waits._to_locator(selector, *args)

    async def click_on_element(self, selector: Selector, *args):
        await self.find_locator(selector, *args).click()

    async def click_and_wait_for_api(self, selector: Selector, api_endpoint: str, *args, method: str = None, status: int = 200):
        def _matches(res):
            return api_endpoint in res.url and res.status == status and (not method or res.request.method == method)

        async with self.page.expect_response(_matches):
            await self.click_on_element(selector, *args)

    async def click_first_element(self, selector: Selector, *args):
        await self.find_locator(selector, *args).first.click()

    async def enter_text(self, selector: Selector, text: str, *args):
        await self.find_locator(selector, *args).fill(text)

    async def mouse_hover(self, selector: Selector, *args):
        await self.find_locator(selector, *args).hover()

    async def select_value_from_dropdown(self, selector: Selector, option_value: str, *args):
        await self.find_locator(selector, *args).select_option(label=option_value)

    async def file_upload(self, selector: Selector, file_path: str, *args):
        await self.find_locator(selector, *args).set_input_files(file_path)

    async def scroll_into_view_if_needed(self, selector: Selector, *args):
        await self.find_locator(selector, *args).scroll_into_view_if_needed()

    async def get_visible_text(self, selector: Selector, *args) -> str:
        return await self.find_locator(selector, *args).inner_text()

    async def get_all_texts(self, selector: Selector, *args) -> list[str]:
        return await self.find_locator(selector, *args).all_inner_texts()

    async def get_attribute_value(self, selector: Selector, attribute_name: str, *args) -> str | None:
        return await self.find_locator(selector, *args).get_attribute(attribute_name)

    def random_string_generator(self, text: str) -> str:
        return f"{text}_{''.join(random.choices(string.ascii_lowercase, k=5))}"

    def write_json_file(self, file_name: str, json_data: dict):
        os.makedirs("./data", exist_ok=True)
        file_path = os.path.join("./data", f"{file_name}.json")
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)

    def read_json_file(self, file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
