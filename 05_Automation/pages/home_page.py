"""Page Object for CampusPe Homepage (/)."""

from pages.base_page import BasePage


class HomePage(BasePage):
    """Encapsulates interactions and locators for https://preprod-5927.campuspe.com/."""

    def load(self):
        return self.open("/")

    @property
    def hero_heading(self):
        return self.page.locator("h1").first

    @property
    def nav_jobs_btn(self):
        return self.page.locator("header").get_by_role("button", name="Jobs").first

    @property
    def nav_sign_in_btn(self):
        return self.page.locator("header").get_by_role("button", name="Sign In").first

    @property
    def nav_sign_up_btn(self):
        return self.page.locator("header").get_by_role("button", name="Sign Up").first

    @property
    def explore_jobs_cta(self):
        return self.page.get_by_role("button", name="Explore Jobs").first

    @property
    def join_waitlist_buttons(self):
        return self.page.get_by_role("button", name="Join Waitlist")

    @property
    def mobile_menu_btn(self):
        return self.page.get_by_role("button", name="Open menu").first

    @property
    def footer(self):
        return self.page.locator("footer").first

    def open_sign_in(self):
        self.nav_sign_in_btn.click()

    def open_sign_up(self):
        self.nav_sign_up_btn.click()
