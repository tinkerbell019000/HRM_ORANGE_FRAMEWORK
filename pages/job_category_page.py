from pages.base_page import BasePage
from utils.test_data import ApiEndpoint, AppRoute, ControlType, JobCategoryData, JobCategoryField, ManagedRecord, ValidationMessage


class JobCategoryPage(BasePage):
    async def open_add_form(self):
        await self.open_add_record(self.INPUT_BY_LABEL, JobCategoryField.NAME)

    async def verify_form_negative(self, control_type: str, field_label: str, invalid_value: str | None = None, expected_error: str = ValidationMessage.REQUIRED, category_name: str | None = None):
        await super().verify_form_negative(AppRoute.JOB_CATEGORIES, self.INPUT_BY_LABEL, JobCategoryField.NAME, control_type, field_label, invalid_value, expected_error, edit_value=category_name, edit_label=JobCategoryField.NAME)

    async def create_category_record_via_api(self, name: str | None = None) -> ManagedRecord:
        target_name = await JobCategoryData.resolve_name("cat", name)
        return await self.create_record_via_api(ApiEndpoint.JOB_CATEGORIES, {"name": target_name}, target_name)

    async def create_category(self, name: str | None = None) -> str:
        target_name = await JobCategoryData.resolve_name("cat", name)
        await self.create_record(self.INPUT_BY_LABEL, JobCategoryField.NAME, [(ControlType.TEXT, JobCategoryField.NAME, target_name)], api_endpoint=ApiEndpoint.JOB_CATEGORIES)
        return target_name

    async def edit_and_verify_category(self, target: ManagedRecord, new_name: str | None = None) -> str:
        updated_name = await JobCategoryData.resolve_name("upd_cat", new_name)
        return await self.edit_and_verify_record(target, updated_name, JobCategoryField.NAME, ApiEndpoint.JOB_CATEGORIES, [(ControlType.TEXT, JobCategoryField.NAME, updated_name)])

    async def delete_categories(self, *categories: ManagedRecord):
        await self.delete_from_table(*(cat.name for cat in categories))
        for cat in categories:
            await cat.clear()
