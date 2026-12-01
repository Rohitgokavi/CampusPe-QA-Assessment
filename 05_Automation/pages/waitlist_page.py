"""Page Object for Coming Soon Waitlist pages (/coming-soon/college, /coming-soon/company)."""

from pages.base_page import BasePage


class WaitlistPage(BasePage):
    """Encapsulates waitlist form elements on College and Employer Coming Soon views."""

    @property
    def heading(self):
        return self.page.locator("h1").first

    @property
    def email_input(self):
        return self.page.locator("input[type='email']").first

    @property
    def notify_me_btn(self):
        return self.page.get_by_role("button", name="Notify Me").first

    def submit_email(self, email: str):
        self.email_input.fill(email)
        self.notify_me_btn.click()
        self.page.wait_for_timeout(800)
