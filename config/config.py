import os


class Config:
    BASE_URL = os.getenv("BASE_URL", "https://opensource-demo.orangehrmlive.com/web/index.php")
    DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "20000"))
    NAVIGATION_TIMEOUT = int(os.getenv("NAVIGATION_TIMEOUT", "60000"))
    USERNAME = os.getenv("ORANGEHRM_USERNAME")
    PASSWORD = os.getenv("ORANGEHRM_PASSWORD")
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    BROWSER = os.getenv("BROWSER", "chrome").lower()

    @classmethod
    def url(cls, route: str = "") -> str:
        if not route:
            return cls.BASE_URL
        return f"{cls.BASE_URL.rstrip('/')}/{route.lstrip('/')}"

    @classmethod
    def validate_credentials(cls):
        if not cls.USERNAME or not cls.PASSWORD:
            raise EnvironmentError("ORANGEHRM_USERNAME and ORANGEHRM_PASSWORD environment variables must be set.")
