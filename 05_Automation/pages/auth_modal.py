"""Page Object for Sign In, Forgot Password, Role Picker, and Candidate Create Account modals."""

from playwright.sync_api import Page


class AuthModal:
    """Encapsulates authentication and registration modal interactions."""

    def __init__(self, page: Page):
        self.page = page

    # --- Sign In ---
    @property
    def sign_in_heading(self):
        return self.page.get_by_text("Welcome Back !", exact=False).first

    @property
    def sign_in_email_input(self):
        return self.page.get_by_placeholder("you@example.com").first

    @property
    def sign_in_password_input(self):
        return self.page.get_by_placeholder("Enter your password").first

    @property
    def show_password_btn(self):
        return self.page.get_by_role("button", name="Show password").first

    @property
    def hide_password_btn(self):
        return self.page.get_by_role("button", name="Hide password").first

    @property
    def sign_in_submit_btn(self):
        return self.page.locator("form").get_by_role("button", name="Sign In").last

    @property
    def forgot_password_link(self):
        return self.page.get_by_role("button", name="Forgot password?").first

    @property
    def send_code_btn(self):
        return self.page.get_by_role("button", name="Send Code").first

    # --- Sign Up Role Picker ---
    @property
    def modal_root(self):
        return self.page.locator(".au-backdrop").first

    @property
    def role_picker_heading(self):
        return self.page.get_by_text("Tell us who you are to get started.", exact=False).first

    @property
    def candidate_role_btn(self):
        return self.modal_root.locator("button", has_text="Candidate").first

    @property
    def college_role_btn(self):
        return self.modal_root.locator("button", has_text="I Represent a College").first

    @property
    def hiring_role_btn(self):
        return self.modal_root.locator("button", has_text="Hiring").first

    # --- Candidate Create Account ---
    @property
    def create_account_heading(self):
        return self.page.get_by_text("Create Account", exact=True).first

    @property
    def name_input(self):
        return self.page.get_by_placeholder("Enter your name").first

    @property
    def mobile_input(self):
        return self.page.get_by_placeholder("10-digit mobile number").first

    @property
    def signup_email_input(self):
        return self.page.get_by_placeholder("Enter your email").first

    @property
    def signup_password_input(self):
        return self.page.get_by_placeholder("Enter your password").first

    @property
    def terms_checkbox(self):
        return self.page.locator("input[type='checkbox']").first

    @property
    def create_account_submit_btn(self):
        return self.page.locator("form").get_by_role("button", name="Create Account").last

    def open_candidate_signup_from_role_picker(self):
        self.candidate_role_btn.click()
        self.create_account_heading.wait_for(state="visible")
