import json
import os
import random
import string
from playwright.async_api import Page, Locator
from utils.waits import Waits
from utils.logger import get_logger
from utils.logger import get_logger

logger = get_logger(__name__)

class ElementActions:
    def __init__(self, page: Page):
        self.page = page
        self.waits = Waits(page)

    async def open_website(self, url: str):
        await self.page.goto(url, wait_until="domcontentloaded")
    async def open_website(self, url: str):
        await self.page.goto(url, wait_until="domcontentloaded")

    def find_locator(self, locator_value: str) -> Locator:
        return self.page.locator(locator_value)

    async def click_on_element(self, locator_value: str):
        await self.find_locator(locator_value).click()

    async def click_first_element(self, locator_value: str):
        await self.find_locator(locator_value).first.click()

    async def enter_text(self, locator_value: str, text: str):
        await self.find_locator(locator_value).fill(text)

    async def mouse_hover(self, locator_value: str):
        await self.find_locator(locator_value).hover()

    async def select_value_from_dropdown(self, locator_value: str, option_value: str):
        await self.find_locator(locator_value).select_option(label=option_value)

    async def file_upload(self, locator_value: str, file_path: str):
        await self.find_locator(locator_value).set_input_files(file_path)

    async def scroll_into_view_if_needed(self, locator_value: str):
        await self.find_locator(locator_value).scroll_into_view_if_needed()

    async def get_visible_text(self, locator_value: str) -> str:
        return await self.find_locator(locator_value).inner_text()

    async def get_all_texts(self, locator_value: str) -> list[str]:
        return await self.find_locator(locator_value).all_inner_texts()

    async def get_attribute_value(self, locator_value: str, attribute_name: str) -> str | None:
        return await self.find_locator(locator_value).get_attribute(attribute_name)

    def random_string_generator(self, text: str) -> str:
        return f"{text}_{''.join(random.choices(string.ascii_lowercase, k=5))}"
    def random_string_generator(self, text: str) -> str:
        return f"{text}_{''.join(random.choices(string.ascii_lowercase, k=5))}"

    def write_json_file(self, file_name: str, json_data: dict):
    def write_json_file(self, file_name: str, json_data: dict):
        os.makedirs("./data", exist_ok=True)
        file_path = os.path.join("./data", f"{file_name}.json")
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)
        file_path = os.path.join("./data", f"{file_name}.json")
        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(json_data, file, indent=2)

    def read_json_file(self, file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def read_json_file(self, file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
