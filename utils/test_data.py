from enum import StrEnum
import random
import string

class AppRoute(StrEnum):
    LOGIN = "/auth/login"
    DASHBOARD = "/dashboard/index"
    ADMIN_USERS = "/admin/viewSystemUsers"
    JOB_CATEGORY = "/admin/jobCategory"

class ApiEndpoint(StrEnum):
    ADMIN_USERS = "/api/v2/admin/users"

class ButtonText(StrEnum):
    ADD = "Add"
    CANCEL = "Cancel"
    DELETE_SELECTED = "Delete Selected"
    CONFIRM_DELETE = "Yes, Delete"
    CANCEL_DELETE = "No, Cancel"

class ToastMessage(StrEnum):
    SAVED = "Successfully Saved"
    UPDATED = "Successfully Updated"
    DELETED = "Successfully Deleted"
    NO_RECORDS = "No Records Found"

class ValidationMessage(StrEnum):
    REQUIRED = "Required"
    INVALID = "Invalid"
    USERNAME_MIN = "Should be at least 5 characters"
    PASSWORD_MIN = "Should have at least 7 characters"
    PASSWORD_MISMATCH = "Passwords do not match"
    ALREADY_EXISTS = "Already exists"
    MAX_LENGTH_50 = "Should not exceed 50 characters"

class SortOrder(StrEnum):
    ASCENDING = "Ascending"
    DESCENDING = "Descending"

class AdminField(StrEnum):
    USER_ROLE = "User Role"
    EMPLOYEE_NAME = "Employee Name"
    STATUS = "Status"
    USERNAME = "Username"
    PASSWORD = "Password"
    CONFIRM_PASSWORD = "Confirm Password"

class UserRole(StrEnum):
    ESS = "ESS"
    ADMIN = "Admin"

class UserStatus(StrEnum):
    ENABLED = "Enabled"
    DISABLED = "Disabled"

class BaseTestData:
    LOGIN_ROUTE = AppRoute.LOGIN
    DASHBOARD_ROUTE = AppRoute.DASHBOARD
    BTN_ADD = ButtonText.ADD
    BTN_CANCEL = ButtonText.CANCEL
    BTN_DELETE_SELECTED = ButtonText.DELETE_SELECTED
    BTN_CONFIRM_DELETE = ButtonText.CONFIRM_DELETE
    BTN_CANCEL_DELETE = ButtonText.CANCEL_DELETE
    LABEL_YES = "Yes"
    ERR_REQUIRED = ValidationMessage.REQUIRED
    ERR_INVALID = ValidationMessage.INVALID
    MSG_SAVED = ToastMessage.SAVED
    MSG_UPDATED = ToastMessage.UPDATED
    MSG_DELETED = ToastMessage.DELETED
    MSG_NO_RECORDS = ToastMessage.NO_RECORDS
    SORT_ORDERS = tuple(SortOrder)

    @classmethod
    def generate_unique_id(cls, prefix: str, length: int = 5) -> str:
        charset = string.ascii_lowercase + string.digits
        suffix = "".join(random.choices(charset, k=length))
        return f"{prefix}_{suffix}"

class AdminValidationData:
    FIELD_USER_ROLE = AdminField.USER_ROLE
    FIELD_EMPLOYEE_NAME = AdminField.EMPLOYEE_NAME
    FIELD_STATUS = AdminField.STATUS
    FIELD_USERNAME = AdminField.USERNAME
    FIELD_PASSWORD = AdminField.PASSWORD
    FIELD_CONFIRM_PASSWORD = AdminField.CONFIRM_PASSWORD
    ERR_USERNAME_MIN = ValidationMessage.USERNAME_MIN
    ERR_PASSWORD_MIN = ValidationMessage.PASSWORD_MIN
    ERR_PASSWORD_MISMATCH = ValidationMessage.PASSWORD_MISMATCH
    DROPDOWN_REQUIRED_CASES = (AdminField.USER_ROLE, AdminField.STATUS)
    ADD_TEXT_VALIDATION_CASES = ((AdminField.USERNAME, "", ValidationMessage.REQUIRED),
        (AdminField.USERNAME, "usr", ValidationMessage.USERNAME_MIN),
        (AdminField.PASSWORD, "123", ValidationMessage.PASSWORD_MIN),
        (AdminField.CONFIRM_PASSWORD, "Mismatch@123", ValidationMessage.PASSWORD_MISMATCH),)
    EDIT_TEXT_VALIDATION_CASES = ((AdminField.USERNAME, "abc", ValidationMessage.USERNAME_MIN, False),
        (AdminField.PASSWORD, "123", ValidationMessage.PASSWORD_MIN, True),
        (AdminField.CONFIRM_PASSWORD, "WrongPass@123", ValidationMessage.PASSWORD_MISMATCH, True),)

class AdminData(BaseTestData, AdminValidationData):
    MENU_ADMIN = "Admin"
    HEADER_ADMIN = "Admin"
    USERS_ROUTE = AppRoute.ADMIN_USERS
    USERS_API_ENDPOINT = ApiEndpoint.ADMIN_USERS
    COL_USERNAME = AdminField.USERNAME
    DEFAULT_ROLE = UserRole.ESS
    UPDATED_ROLE = UserRole.ADMIN
    DEFAULT_STATUS = UserStatus.ENABLED
    UPDATED_STATUS = UserStatus.DISABLED
    EMPLOYEE_HINT = "a"
    INVALID_EMPLOYEE = "InvalidEmployeeXYZ"
    VALID_PASSWORD = "TestUser@123"
    UPDATED_PASSWORD = "UpdatedUser@123"
    ERR_REQUIRED = "Required"
    ERR_INVALID = "Invalid"
    ERR_USERNAME_MIN = "Should be at least 5 characters"
    ERR_PASSWORD_MIN = "Should have at least 7 characters"
    ERR_PASSWORD_MISMATCH = "Passwords do not match"
    MSG_SAVED = "Successfully Saved"
    MSG_UPDATED = "Successfully Updated"
    MSG_DELETED = "Successfully Deleted"
    MSG_NO_RECORDS = "No Records Found"
    DROPDOWN_REQUIRED_CASES = ["User Role", "Status"]
    ADD_TEXT_VALIDATION_CASES = [("Username", "", ERR_REQUIRED),("Username", "usr", ERR_USERNAME_MIN),("Password", "123", ERR_PASSWORD_MIN),("Confirm Password", "Mismatch@123", ERR_PASSWORD_MISMATCH),]

    EDIT_TEXT_VALIDATION_CASES = [("Username", "abc", ERR_USERNAME_MIN, False),("Password", "123", ERR_PASSWORD_MIN, True),("Confirm Password", "WrongPass@123", ERR_PASSWORD_MISMATCH, True),]

    SORT_ORDERS = ["Ascending", "Descending"]

    @staticmethod
    def random_username(prefix: str = "usr") -> str:
        suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=5))
        return f"{prefix}_{suffix}"

    @staticmethod
    def sorting_usernames(count: int = 3) -> tuple[str, list[str]]:
        batch = AdminData.random_username("srt")
        return batch, [AdminData.random_username(f"{batch}_{idx}") for idx in range(1, count + 1)]


class JobCategoryData:
    FIELD_NAME = "Name"
    ERR_REQUIRED = "Required"
    ERR_ALREADY_EXISTS = "Already exists"
    ERR_MAX_LENGTH = "Should not exceed 50 characters"
    MSG_SAVED = "Successfully Saved"
    MSG_UPDATED = "Successfully Updated"
    MSG_DELETED = "Successfully Deleted"
    ADD_NAME_VALIDATION_CASES = [("", ERR_REQUIRED),("   ", ERR_REQUIRED),("A" * 51, ERR_MAX_LENGTH),]

    EDIT_NAME_VALIDATION_CASES = [("", ERR_REQUIRED),("   ", ERR_REQUIRED),]

    @staticmethod
    def random_category_name(prefix: str = "JobCat") -> str:
        suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=5))
        return f"{prefix}_{suffix}"

    @staticmethod
    def multiple_category_names(count: int = 3) -> list[str]:
        return [JobCategoryData.random_category_name("BulkCat") for _ in range(count)]
