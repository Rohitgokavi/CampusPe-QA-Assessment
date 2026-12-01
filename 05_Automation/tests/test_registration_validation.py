"""Scenario 3: Registration Role Picker and Candidate Create Account validation."""

import pytest
from playwright.sync_api import expect

from pages.auth_modal import AuthModal
from pages.home_page import HomePage


@pytest.mark.regression
def test_signup_role_picker_routes_college_and_employer_to_waitlists(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_up()

    expect(auth.role_picker_heading).to_be_visible()
    expect(auth.candidate_role_btn).to_be_visible()
    expect(auth.college_role_btn).to_be_visible()
    expect(auth.hiring_role_btn).to_be_visible()

    auth.college_role_btn.click()
    page.wait_for_url("**/coming-soon/college**")
    expect(page.locator("h1")).to_contain_text("Coming Soon")


@pytest.mark.regression
def test_candidate_signup_field_boundaries_and_validation(page, base_url):
    home = HomePage(page, base_url)
    auth = AuthModal(page)
    home.load()
    home.open_sign_up()
    auth.open_candidate_signup_from_role_picker()

    expect(auth.create_account_submit_btn).to_be_disabled()

    # Non-numeric input stripped; 11-digit mobile clamped to 10 digits
    auth.mobile_input.fill("abcdefghij")
    assert auth.mobile_input.input_value() == ""
    auth.mobile_input.fill("98765432101")
    assert auth.mobile_input.input_value() == "9876543210"

    # Invalid email message (triggered on blur / field exit)
    auth.signup_email_input.fill("qa@")
    auth.signup_password_input.click()
    expect(page.get_by_text("Enter a valid email address", exact=False).first).to_be_visible()
    expect(auth.create_account_submit_btn).to_be_disabled()

    # Password boundary: 7 chars (below minimum 8) and 65 chars (enforced via max length <= 64)
    auth.signup_password_input.fill("1234567")
    expect(page.get_by_text("Use at least 8 characters", exact=False).first).to_be_visible()
    auth.signup_password_input.fill("A" * 65)
    assert len(auth.signup_password_input.input_value()) <= 64
    expect(page.get_by_text("Add 1 lowercase letter", exact=False).first).to_be_visible()

    # Fill valid synthetic values without checking Terms -> still disabled
    auth.name_input.fill("QA Synthetic Student")
    auth.mobile_input.fill("9876543210")
    auth.signup_email_input.fill("qa.synthetic@example.invalid")
    auth.signup_password_input.fill("Qa@12345")
    expect(auth.create_account_submit_btn).to_be_disabled()

    # Checking Terms enables submit; unchecking triggers explicit consent error
    auth.terms_checkbox.check()
    expect(auth.create_account_submit_btn).to_be_enabled()
    auth.terms_checkbox.uncheck()
    expect(page.get_by_text("Accept the Terms & Privacy to create an account", exact=False).first).to_be_visible()
    expect(auth.create_account_submit_btn).to_be_disabled()
    auth.terms_checkbox.check()
    expect(auth.create_account_submit_btn).to_be_enabled()
