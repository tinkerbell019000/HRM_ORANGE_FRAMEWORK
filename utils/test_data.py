import random
import string


class AdminData:
    DEFAULT_ROLE = "ESS"
    UPDATED_ROLE = "Admin"
    DEFAULT_STATUS = "Enabled"
    UPDATED_STATUS = "Disabled"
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
