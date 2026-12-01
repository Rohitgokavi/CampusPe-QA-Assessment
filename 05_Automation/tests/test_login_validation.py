"""Scenario 2: Sign In and Forgot Password form validation and error handling."""

import pytest
from playwright.sync_api import expect

from pages.auth_modal import AuthModal
from pages.home_page import HomePage


@pytest.mark.smoke
@pytest.mark.regression
def test_sign_in_empty_and_malformed_email_keeps_submit_disabled(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_in()

    expect(auth.sign_in_heading).to_be_visible()
    expect(auth.sign_in_submit_btn).to_be_disabled()

    auth.sign_in_email_input.fill("not-an-email")
    auth.sign_in_password_input.fill("SomePass123!")
    expect(auth.sign_in_submit_btn).to_be_disabled()


@pytest.mark.regression
def test_sign_in_password_visibility_toggle(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_in()

    auth.sign_in_password_input.fill("SecretPass!9")
    assert auth.sign_in_password_input.get_attribute("type") == "password"

    auth.show_password_btn.click()
    assert auth.sign_in_password_input.get_attribute("type") == "text"

    auth.hide_password_btn.click()
    assert auth.sign_in_password_input.get_attribute("type") == "password"


@pytest.mark.regression
def test_sign_in_nonexistent_credentials_returns_401_and_error(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_in()

    auth.sign_in_email_input.fill("qa.nonexistent.test@example.invalid")
    auth.sign_in_password_input.fill("WrongPassword123!")
    expect(auth.sign_in_submit_btn).to_be_enabled()

    with page.expect_response(lambda r: "/api/auth/login" in r.url and r.request.method == "POST") as resp_info:
        auth.sign_in_submit_btn.click()

    resp = resp_info.value
    # 401 on invalid credentials; 429 if repeated runs trigger backend auth rate limiting
    assert resp.status in (401, 429), f"Unexpected login status {resp.status}"
    if resp.status == 401:
        expect(page.get_by_text("Email or password is incorrect.", exact=False).first).to_be_visible()
    else:
        expect(page.locator("[role='alert'], form").first).to_be_visible()


@pytest.mark.regression
def test_forgot_password_validation_and_unknown_account(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_in()
    auth.forgot_password_link.click()

    email_input = page.get_by_placeholder("you@example.com").first
    email_input.fill("abc")
    expect(auth.send_code_btn).to_be_disabled()

    email_input.fill("qa.nonexistent.test@example.invalid")
    expect(auth.send_code_btn).to_be_enabled()

    with page.expect_response(lambda r: "/api/auth/password/forgot" in r.url and r.request.method == "POST") as resp_info:
        auth.send_code_btn.click()

    resp_status = resp_info.value.status
    assert resp_status in (404, 429), f"Unexpected forgot-password status {resp_status}"
    if resp_status == 404:
        expect(page.get_by_text("No CampusPe account uses this email address", exact=False).first).to_be_visible()
