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
    PIM_EMPLOYEES = "/pim/viewEmployeeList"
    LEAVE_LIST = "/leave/viewLeaveList"
    TIME_TIMESHEETS = "/time/viewEmployeeTimesheet"
    RECRUITMENT_CANDIDATES = "/recruitment/viewCandidates"
    MY_INFO = "/pim/viewMyDetails"
    PERFORMANCE_REVIEWS = "/performance/searchEvaluatePerformanceReview"
    DIRECTORY = "/directory/viewDirectory"
    CLAIM_REQUESTS = "/claim/viewAssignClaim"
    BUZZ = "/buzz/viewBuzz"


class ApiEndpoint(StrEnum):
    ADMIN_USERS = "/api/v2/admin/users"
    PIM_EMPLOYEES = "/api/v2/pim/employees"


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
    ALREADY_EXISTS = "Already exists"
    INVALID = "Invalid"
    MIN_LENGTH_5 = "Should be at least 5 characters"
    MIN_LENGTH_7 = "Should have at least 7 characters"
    MAX_LENGTH = "Should not exceed {} characters"
    PASSWORD_NO_NUMBER = "Your password must contain minimum 1 number"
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


class BaseTestData:
    LABEL_YES = "Yes"
    SORT_ORDERS = [SortOrder.ASCENDING, SortOrder.DESCENDING]

    @classmethod
    def generate_unique_id(cls, prefix: str, length: int = 5) -> str:
        charset = string.ascii_lowercase + string.digits
        suffix = "".join(random.choices(charset, k=length))
        return f"{prefix}_{suffix}"


class DashboardData(BaseTestData):
    MENU_DASHBOARD = "Dashboard"
    HEADER_DASHBOARD = "Dashboard"


class AdminData(BaseTestData):
    MENU_ADMIN = "Admin"
    HEADER_ADMIN = "Admin"
    DEFAULT_ROLE = UserRole.ESS
    UPDATED_ROLE = UserRole.ADMIN
    DEFAULT_STATUS = UserStatus.ENABLED
    UPDATED_STATUS = UserStatus.DISABLED
    EMPLOYEE_HINT = "a"
    INVALID_EMPLOYEE = "InvalidEmployeeXYZ"
    VALID_PASSWORD = "TestUser@123"
    UPDATED_PASSWORD = "UpdatedUser@123"
    DROPDOWN_REQUIRED_CASES = [AdminField.USER_ROLE, AdminField.STATUS]
    ADD_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "", ValidationMessage.REQUIRED), (AdminField.USERNAME, "   ", ValidationMessage.REQUIRED), (AdminField.USERNAME, "usr", ValidationMessage.MIN_LENGTH_5), (AdminField.USERNAME, "u" * 41, ValidationMessage.MAX_LENGTH.format(40)), (AdminField.PASSWORD, "", ValidationMessage.REQUIRED), (AdminField.PASSWORD, "123", ValidationMessage.MIN_LENGTH_7), (AdminField.PASSWORD, "PasswordOnly", ValidationMessage.PASSWORD_NO_NUMBER), (AdminField.PASSWORD, "P1" + "a" * 63, ValidationMessage.MAX_LENGTH.format(64)), (AdminField.CONFIRM_PASSWORD, "", ValidationMessage.PASSWORDS_DO_NOT_MATCH), (AdminField.CONFIRM_PASSWORD, "Mismatch@123", ValidationMessage.PASSWORDS_DO_NOT_MATCH)]
    EDIT_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "", ValidationMessage.REQUIRED, False), (AdminField.USERNAME, "abc", ValidationMessage.MIN_LENGTH_5, False), (AdminField.PASSWORD, "", ValidationMessage.REQUIRED, True), (AdminField.PASSWORD, "123", ValidationMessage.MIN_LENGTH_7, True), (AdminField.CONFIRM_PASSWORD, "WrongPass@123", ValidationMessage.PASSWORDS_DO_NOT_MATCH, True)]

    @classmethod
    def resolve_username(cls, prefix: str = "usr", username: str | None = None) -> str:
        return username or cls.generate_unique_id(prefix)

    @classmethod
    def sorting_usernames(cls, count: int = 3) -> list[str]:
        return [cls.generate_unique_id(f"srt_{idx}") for idx in range(1, count + 1)]


class ManagedRecord:
    def __init__(self, name: str | None = None):
        self.name = name

    def rename(self, new_name: str) -> str:
        self.name = new_name
        return new_name

    def clear(self):
        self.name = None
