import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    BASE_URL = (os.getenv("BASE_URL") or "").strip() or None
    DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "30000"))
    NAVIGATION_TIMEOUT = int(os.getenv("NAVIGATION_TIMEOUT", "60000"))
    USERNAME = (os.getenv("ORANGEHRM_USERNAME") or "").strip() or None
    PASSWORD = (os.getenv("ORANGEHRM_PASSWORD") or "").strip() or None
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    BROWSER = os.getenv("BROWSER", "chrome").lower()

    @classmethod
    async def url(cls, route: str = "") -> str:
        if not cls.BASE_URL:
            raise EnvironmentError("BASE_URL environment variable must be set.")
        return cls.BASE_URL if not route else f"{cls.BASE_URL.rstrip('/')}/{route.lstrip('/')}"

    @classmethod
    async def validate_credentials(cls):
        if not cls.BASE_URL or not cls.USERNAME or not cls.PASSWORD:
            raise EnvironmentError("BASE_URL, ORANGEHRM_USERNAME, and ORANGEHRM_PASSWORD must be set.")
