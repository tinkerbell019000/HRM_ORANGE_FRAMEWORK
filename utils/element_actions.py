from utils.waits import Waits
from utils.logger import get_logger
import json
import os
import random
import string
from datetime import date
from random import Random
from tokenize import String
from playwright.async_api import Page, Locator
from utils.waits import Waits

logger = get_logger(__name__)


class ElementActions:
    def __init__(self, page: Page):
        self.page = page
        self.waits = Waits(page)

    async def open_website(self, url):
        await self.page.goto(url)

    def find_locator(self, locator_value):
        return self.page.locator(locator_value)

    async def click_on_element(self, locator_value):
        locator = self.find_locator(locator_value)
        await locator.click()

    async def enter_text(self, locator_value, text):
        textbox = self.find_locator(locator_value)
        await textbox.click()
        await textbox.clear()
        await textbox.fill(text)

    async def mouse_hover(self, locator_value):
        await self.find_locator(locator_value).hover()

    async def select_value_from_dropdown(self, locator_value, option_value):
        await self.find_locator(locator_value).select_option(label=option_value)

    async def file_upload(self, locator_value, file_path):
        await self.find_locator(locator_value).set_input_files(file_path)

    async def scroll_into_view_if_needed(self, locator_value):
        await self.find_locator(locator_value).scroll_into_view_if_needed()

    async def get_visible_text(self,locator_value):
        return await self.find_locator(locator_value).inner_text()

    async def get_attribute_value(self, locator_value, attribute_name):
        return await self.find_locator(locator_value).get_attribute(attribute_name)

    def random_string_generator(self, text):
        return text + '_'+''.join(random.choices(string.ascii_lowercase, k=5))

    def write_json_file(self, fileName, jsonData):
        os.makedirs("./data", exist_ok=True)
        file_path = os.path.join('./data', fileName + '.json')
        with open(file_path, 'w') as file:
            json.dump(jsonData, file)

    def read_json_file(self, fileName):
        with open(fileName, 'r') as file:
            data = json.load(file)
            return data

    async def click_first_element(self, locator_value):
        await self.find_locator(locator_value).first.click()

    async def get_all_texts(self, locator_value):
        return await self.find_locator(locator_value).all_inner_texts()