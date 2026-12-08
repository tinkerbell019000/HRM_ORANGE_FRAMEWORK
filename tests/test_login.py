import pytest
from pages.login_page import LoginPage

async def test_valid_admin_login(login_page: LoginPage):
    await login_page.ensure_logged_out()
    await login_page.login()
    await login_page.verify_login_success()
 
    
