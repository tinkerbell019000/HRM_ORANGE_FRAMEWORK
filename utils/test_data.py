import random
import string
from enum import IntEnum, StrEnum


class HttpStatus(IntEnum):
    OK = 200
    CREATED = 201
    NO_CONTENT = 204
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    SERVER_ERROR = 500


class AppRoute(StrEnum):
    LOGIN = "/auth/login"
    DASHBOARD = "/dashboard/index"
    ADMIN_USERS = "/admin/viewSystemUsers"
    JOB_CATEGORIES = "/admin/jobCategory"
    PIM_EMPLOYEES = "/pim/viewEmployeeList"
    LEAVE_LIST = "/leave/viewLeaveList"
    TIME_TIMESHEETS = "/time/viewEmployeeTimesheet"
    RECRUITMENT_CANDIDATES = "/recruitment/viewCandidates"
    MY_INFO = "/pim/viewMyDetails"
    PERFORMANCE_REVIEWS = "/performance/searchEvaluatePerformanceReview"
    DIRECTORY = "/directory/viewDirectory"
    CLAIM_REQUESTS = "/claim/viewAssignClaim"
    BUZZ = "/buzz/viewBuzz"
    INVALID_ROUTE = "/admin/nonExistentPageXYZ"


class ApiEndpoint(StrEnum):
    ADMIN_USERS = "/api/v2/admin/users"
    JOB_CATEGORIES = "/api/v2/admin/job-categories"
    PIM_EMPLOYEES = "/api/v2/pim/employees"


class ControlType(StrEnum):
    TEXT = "text"
    TEXTAREA = "textarea"
    DROPDOWN = "dropdown"
    AUTOCOMPLETE = "autocomplete"
    CHECKBOX = "checkbox"
    RADIO = "radio"


class ButtonText(StrEnum):
    ADD = "Add"
    SAVE = "Save"
    SEARCH = "Search"
    RESET = "Reset"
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
    ALREADY_EXISTS = "Already exists"
    INVALID = "Invalid"
    MIN_LENGTH_5 = "Should be at least 5 characters"
    MIN_LENGTH_7 = "Should have at least 7 characters"
    MAX_LENGTH = "Should not exceed {} characters"
    PASSWORD_NO_NUMBER = "Your password must contain minimum 1 number"
    PASSWORD_NO_LOWERCASE = "Your password must contain minimum 1 lower-case letter"
    PASSWORD_NO_SPACES = "Your password should not contain spaces"
    PASSWORDS_DO_NOT_MATCH = "Passwords do not match"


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


class JobCategoryField(StrEnum):
    NAME = "Name"
    COLUMN_NAME = "Job Category"


class BaseTestData:
    LABEL_YES = "Yes"
    SORT_ORDERS = [SortOrder.ASCENDING, SortOrder.DESCENDING]

    @classmethod
    async def generate_unique_id(cls, prefix: str, length: int = 5) -> str:
        charset = string.ascii_lowercase + string.digits
        suffix = "".join(random.choices(charset, k=length))
        return f"{prefix}_{suffix}"


class DashboardData(BaseTestData):
    MENU_DASHBOARD = "Dashboard"
    HEADER_DASHBOARD = "Dashboard"


class AdminData(BaseTestData):
    MENU_ADMIN = "Admin"
    HEADER_ADMIN = "Admin"
    PAGE_HEADING = "System Users"
    ADD_HEADING = "Add User"
    EDIT_HEADING = "Edit User"
    BULK_PREFIX = "zzz_blk"
    NON_EXISTENT_USERNAME = "non_existent_user_xyz_999"
    DEFAULT_ROLE = UserRole.ESS
    UPDATED_ROLE = UserRole.ADMIN
    DEFAULT_STATUS = UserStatus.ENABLED
    UPDATED_STATUS = UserStatus.DISABLED
    EMPLOYEE_HINT = "a"
    INVALID_EMPLOYEE = "InvalidEmployeeXYZ"
    VALID_PASSWORD = "TestUser@123"
    UPDATED_PASSWORD = "UpdatedUser@123"
    DROPDOWN_REQUIRED_CASES = [AdminField.USER_ROLE, AdminField.STATUS]
    ADD_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "", ValidationMessage.REQUIRED), (AdminField.USERNAME, "   ", ValidationMessage.REQUIRED), (AdminField.USERNAME, "usr", ValidationMessage.MIN_LENGTH_5), (AdminField.USERNAME, "u" * 41, ValidationMessage.MAX_LENGTH.format(40)), (AdminField.PASSWORD, "123", ValidationMessage.MIN_LENGTH_7), (AdminField.PASSWORD, "PasswordOnly", ValidationMessage.PASSWORD_NO_NUMBER), (AdminField.PASSWORD, "PASSWORD123", ValidationMessage.PASSWORD_NO_LOWERCASE), (AdminField.PASSWORD, "Test User@123", ValidationMessage.PASSWORD_NO_SPACES), (AdminField.PASSWORD, "P1" + "a" * 63, ValidationMessage.MAX_LENGTH.format(64)), (AdminField.CONFIRM_PASSWORD, "", ValidationMessage.PASSWORDS_DO_NOT_MATCH), (AdminField.CONFIRM_PASSWORD, "Mismatch@123", ValidationMessage.PASSWORDS_DO_NOT_MATCH)]
    EDIT_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "", ValidationMessage.REQUIRED, False), (AdminField.USERNAME, "abc", ValidationMessage.MIN_LENGTH_5, False), (AdminField.PASSWORD, "123", ValidationMessage.MIN_LENGTH_7, True), (AdminField.CONFIRM_PASSWORD, "WrongPass@123", ValidationMessage.PASSWORDS_DO_NOT_MATCH, True)]

    @classmethod
    async def resolve_username(cls, prefix: str = "usr", username: str | None = None) -> str:
        return username or await cls.generate_unique_id(prefix)

    @classmethod
    async def sorting_usernames(cls, count: int = 2) -> list[str]:
        return [await cls.generate_unique_id(f"srt_{idx}") for idx in range(1, count + 1)]

    @classmethod
    async def bulk_usernames(cls, count: int = 2) -> list[str]:
        batch_tag = await cls.generate_unique_id(cls.BULK_PREFIX, length=4)
        return [await cls.generate_unique_id(f"{batch_tag}_{idx}", length=3) for idx in range(1, count + 1)]


class JobCategoryData(BaseTestData):
    TOP_MENU_JOB = "Job"
    SUB_MENU_CATEGORIES = "Job Categories"
    PAGE_HEADING = "Job Categories"
    ADD_HEADING = "Add Job Category"
    EDIT_HEADING = "Edit Job Category"
    BULK_PREFIX = "blk_cat"
    NEGATIVE_CASES = [(ControlType.TEXT, JobCategoryField.NAME, "", ValidationMessage.REQUIRED), (ControlType.TEXT, JobCategoryField.NAME, "   ", ValidationMessage.REQUIRED), (ControlType.TEXT, JobCategoryField.NAME, "c" * 51, ValidationMessage.MAX_LENGTH.format(50))]

    @classmethod
    async def resolve_name(cls, prefix: str = "cat", name: str | None = None) -> str:
        return name or await cls.generate_unique_id(prefix)

    @classmethod
    async def bulk_names(cls, count: int = 2) -> list[str]:
        return [await cls.generate_unique_id(f"{cls.BULK_PREFIX}_{idx}") for idx in range(1, count + 1)]


class ManagedRecord:
    def __init__(self, name: str | None = None, record_id: int | None = None):
        self.name = name
        self.record_id = record_id

    async def rename(self, new_name: str, record_id: int | None = None) -> str:
        self.name = new_name
        if record_id is not None:
            self.record_id = record_id
        return new_name

    async def clear(self):
        self.name = None
        self.record_id = None
