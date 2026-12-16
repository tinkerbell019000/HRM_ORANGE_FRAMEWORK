import random
import string
from enum import StrEnum


class AppRoute(StrEnum):
    LOGIN = "/auth/login"
    DASHBOARD = "/dashboard/index"
    ADMIN_USERS = "/admin/viewSystemUsers"
    JOB_CATEGORY = "/admin/jobCategory"
    JOB_TITLES = "/admin/viewJobTitleList"
    PAY_GRADES = "/admin/viewPayGrades"
    PAY_GRADE_EDIT = "/admin/payGrade/"


class ApiEndpoint(StrEnum):
    ADMIN_USERS = "/api/v2/admin/users"
    JOB_CATEGORIES = "/api/v2/admin/job-categories"
    JOB_TITLES = "/api/v2/admin/job-titles"
    PAY_GRADES = "/api/v2/admin/pay-grades"
    PAY_GRADE_CURRENCIES = "/currencies"


class ButtonText(StrEnum):
    ADD = "Add"
    CANCEL = "Cancel"
    SAVE = "Save"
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
    MAX_LENGTH_100 = "Should not exceed 100 characters"
    MAX_LENGTH_400 = "Should not exceed 400 characters"
    FILE_SIZE_EXCEEDED = "Attachment Size Exceeded"
    VALID_NUMBER = "Should be a valid number"
    MAX_SALARY_HIGHER = "Should be higher than Minimum Salary"
    SALARY_MAX_DIGITS = "Should be less than 1,000,000,000"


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


class JobTitleField(StrEnum):
    JOB_TITLE = "Job Title"
    JOB_DESCRIPTION = "Job Description"
    JOB_SPECIFICATION = "Job Specification"
    NOTE = "Note"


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
    SORT_ORDERS = [SortOrder.ASCENDING, SortOrder.DESCENDING]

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
    DROPDOWN_REQUIRED_CASES = [AdminField.USER_ROLE, AdminField.STATUS]
    ADD_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "", ValidationMessage.REQUIRED), (AdminField.USERNAME, "usr", ValidationMessage.USERNAME_MIN), (AdminField.PASSWORD, "123", ValidationMessage.PASSWORD_MIN), (AdminField.CONFIRM_PASSWORD, "Mismatch@123", ValidationMessage.PASSWORD_MISMATCH)]
    EDIT_TEXT_VALIDATION_CASES = [(AdminField.USERNAME, "abc", ValidationMessage.USERNAME_MIN, False), (AdminField.PASSWORD, "123", ValidationMessage.PASSWORD_MIN, True), (AdminField.CONFIRM_PASSWORD, "WrongPass@123", ValidationMessage.PASSWORD_MISMATCH, True)]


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

    @staticmethod
    def random_username(prefix: str = "usr") -> str:
        return BaseTestData.generate_unique_id(prefix)

    @staticmethod
    def sorting_usernames(count: int = 3) -> tuple[str, list[str]]:
        batch = AdminData.random_username("srt")
        return batch, [AdminData.random_username(f"{batch}_{idx}") for idx in range(1, count + 1)]


class JobCategoryData(BaseTestData):
    MENU_ADMIN = "Admin"
    TOP_NAV_JOB = "Job"
    SUB_MENU_JOB_CATEGORIES = "Job Categories"
    HEADER_JOB_CATEGORIES = "Job Categories"
    ROUTE = AppRoute.JOB_CATEGORY
    API_ENDPOINT = ApiEndpoint.JOB_CATEGORIES
    FIELD_NAME = "Name"
    ERR_ALREADY_EXISTS = ValidationMessage.ALREADY_EXISTS
    ERR_MAX_LENGTH = ValidationMessage.MAX_LENGTH_50
    ADD_NAME_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("A" * 51, ValidationMessage.MAX_LENGTH_50)]
    EDIT_NAME_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("A" * 51, ValidationMessage.MAX_LENGTH_50)]

    @staticmethod
    def random_category_name(prefix: str = "JobCat") -> str:
        return BaseTestData.generate_unique_id(prefix)

    @staticmethod
    def multiple_category_names(count: int = 3) -> list[str]:
        batch = BaseTestData.generate_unique_id("BulkCat")
        return [BaseTestData.generate_unique_id(f"{batch}_{idx}") for idx in range(1, count + 1)]


class JobTitleData(BaseTestData):
    MENU_ADMIN = "Admin"
    TOP_NAV_JOB = "Job"
    SUB_MENU_JOB_TITLES = "Job Titles"
    HEADER_JOB_TITLES = "Job Titles"
    ROUTE = AppRoute.JOB_TITLES
    API_ENDPOINT = ApiEndpoint.JOB_TITLES
    FIELD_TITLE = JobTitleField.JOB_TITLE
    FIELD_DESCRIPTION = JobTitleField.JOB_DESCRIPTION
    FIELD_SPECIFICATION = JobTitleField.JOB_SPECIFICATION
    FIELD_NOTE = JobTitleField.NOTE
    SPEC_ACTION_KEEP = "Keep Current"
    SPEC_ACTION_DELETE = "Delete Current"
    SPEC_ACTION_REPLACE = "Replace Current"
    DEFAULT_DESCRIPTION = "Automated job description for role responsibilities."
    UPDATED_DESCRIPTION = "Updated job description with revised scope."
    DEFAULT_NOTE = "Created via Playwright automation suite."
    UPDATED_NOTE = "Updated note via Playwright automation suite."
    ERR_ALREADY_EXISTS = ValidationMessage.ALREADY_EXISTS
    ERR_MAX_100 = ValidationMessage.MAX_LENGTH_100
    ERR_MAX_400 = ValidationMessage.MAX_LENGTH_400
    ERR_FILE_SIZE = ValidationMessage.FILE_SIZE_EXCEEDED
    ADD_TITLE_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("T" * 101, ValidationMessage.MAX_LENGTH_100)]
    EDIT_TITLE_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("T" * 101, ValidationMessage.MAX_LENGTH_100)]
    TEXTAREA_VALIDATION_CASES = [(JobTitleField.JOB_DESCRIPTION, "D" * 401, ValidationMessage.MAX_LENGTH_400), (JobTitleField.NOTE, "N" * 401, ValidationMessage.MAX_LENGTH_400)]

    @staticmethod
    def random_job_title(prefix: str = "QAEng") -> str:
        return BaseTestData.generate_unique_id(prefix)

    @staticmethod
    def multiple_job_titles(count: int = 3) -> list[str]:
        batch = BaseTestData.generate_unique_id("BulkJob")
        return [BaseTestData.generate_unique_id(f"{batch}_{idx}") for idx in range(1, count + 1)]


class PayGradeField(StrEnum):
    NAME = "Name"
    CURRENCY = "Currency"
    MINIMUM_SALARY = "Minimum Salary"
    MAXIMUM_SALARY = "Maximum Salary"


class PayGradeData(BaseTestData):
    MENU_ADMIN = "Admin"
    TOP_NAV_JOB = "Job"
    SUB_MENU_PAY_GRADES = "Pay Grades"
    HEADER_PAY_GRADES = "Pay Grades"
    SECTION_CURRENCIES = "Currencies"
    ROUTE = AppRoute.PAY_GRADES
    API_ENDPOINT = ApiEndpoint.PAY_GRADES
    FIELD_NAME = PayGradeField.NAME
    FIELD_CURRENCY = PayGradeField.CURRENCY
    FIELD_MIN_SALARY = PayGradeField.MINIMUM_SALARY
    FIELD_MAX_SALARY = PayGradeField.MAXIMUM_SALARY
    CURRENCY_USD = "USD - United States Dollar"
    CURRENCY_USD_LABEL = "United States Dollar"
    CURRENCY_EUR = "EUR - Euro"
    CURRENCY_EUR_LABEL = "Euro"
    EMPTY_SALARY = ""
    MIN_SALARY_DEFAULT = "30000"
    MAX_SALARY_DEFAULT = "60000"
    MIN_SALARY_UPDATED = "45000"
    MAX_SALARY_UPDATED = "90000"
    MIN_SALARY_INVALID_HIGH = "70000"
    MAX_SALARY_INVALID_LOW = "50000"
    ADD_NAME_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("P" * 51, ValidationMessage.MAX_LENGTH_50)]
    EDIT_NAME_VALIDATION_CASES = [("", ValidationMessage.REQUIRED), ("   ", ValidationMessage.REQUIRED), ("P" * 51, ValidationMessage.MAX_LENGTH_50)]
    CURRENCY_SALARY_VALIDATION_CASES = [(PayGradeField.MINIMUM_SALARY, "abc", "", ValidationMessage.VALID_NUMBER), (PayGradeField.MINIMUM_SALARY, "-500", "", ValidationMessage.VALID_NUMBER), (PayGradeField.MINIMUM_SALARY, "1000000000", "", ValidationMessage.SALARY_MAX_DIGITS), (PayGradeField.MAXIMUM_SALARY, "50000", "abc", ValidationMessage.VALID_NUMBER), (PayGradeField.MAXIMUM_SALARY, "50000", "-100", ValidationMessage.VALID_NUMBER), (PayGradeField.MAXIMUM_SALARY, "50000", "1000000000", ValidationMessage.SALARY_MAX_DIGITS), (PayGradeField.MAXIMUM_SALARY, "50000", "40000", ValidationMessage.MAX_SALARY_HIGHER), (PayGradeField.MAXIMUM_SALARY, "50000", "50000", ValidationMessage.MAX_SALARY_HIGHER)]

    @staticmethod
    def random_pay_grade_name(prefix: str = "PayGrd") -> str:
        return BaseTestData.generate_unique_id(prefix)

    @staticmethod
    def multiple_pay_grade_names(count: int = 3) -> list[str]:
        batch = BaseTestData.generate_unique_id("BulkGrd")
        return [BaseTestData.generate_unique_id(f"{batch}_{idx}") for idx in range(1, count + 1)]
