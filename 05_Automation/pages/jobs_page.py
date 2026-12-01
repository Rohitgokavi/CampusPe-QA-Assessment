"""Page Object for CampusPe Live Jobs Search & Filtering (/jobs/)."""

import re
from pages.base_page import BasePage


class JobsPage(BasePage):
    """Encapsulates job feed, filters, pagination, drawer, resume modal, and AI search bar."""

    def load(self, query: str = ""):
        return self.open(f"/jobs/{query}")

    @property
    def page_heading(self):
        return self.page.locator("h1", has_text="Job Search").first

    @property
    def match_count_text(self):
        return self.page.locator("text=/\\d[\\d,]*\\s+(available jobs|jobs match your filters)/i").first

    def get_total_count_number(self) -> int:
        raw = self.match_count_text.inner_text()
        m = re.search(r"([\d,]+)", raw)
        return int(m.group(1).replace(",", "")) if m else 0

    @property
    def job_cards_view_details(self):
        return self.page.get_by_role("button", name="View Details")

    def click_job_type_pill(self, label: str):
        self.page.get_by_role("button", name=label, exact=True).first.click()
        self.page.wait_for_timeout(700)

    def select_region(self, label: str):
        self.page.get_by_role("button", name=label, exact=True).first.click()
        self.page.wait_for_timeout(700)

    @property
    def location_input(self):
        return self.page.get_by_placeholder("Location").first

    def filter_location_city(self, typed: str, autocomplete_option: str | None = None):
        self.location_input.fill(typed)
        self.page.wait_for_timeout(400)
        if autocomplete_option:
            self.page.get_by_text(autocomplete_option, exact=True).first.click()
        else:
            self.location_input.press("Enter")
        self.page.wait_for_timeout(900)

    def select_dropdown_option(self, trigger_label: str, option_prefix: str):
        trigger = self.page.locator("button", has_text=trigger_label).first
        trigger.scroll_into_view_if_needed()
        trigger.click()
        self.page.wait_for_timeout(300)
        self.page.locator("button, label, [role='option'], [role='menuitem'], li").filter(
            has_text=re.compile(rf"^{re.escape(option_prefix)}")
        ).last.click()
        self.page.wait_for_timeout(900)

    @property
    def clear_filters_btn(self):
        return self.page.get_by_role("button", name="Clear filters").first

    @property
    def load_more_btn(self):
        return self.page.get_by_role("button", name="Load more jobs").first

    @property
    def ai_search_input(self):
        return self.page.get_by_placeholder("Ask CampusPe anything...").first

    @property
    def ai_search_submit_btn(self):
        return self.page.locator("form").get_by_role("button", name="Search").last

    def submit_ai_search(self, query: str):
        self.ai_search_input.fill(query)
        self.ai_search_submit_btn.click()
        self.page.wait_for_timeout(1800)

    @property
    def upload_resume_btn(self):
        return self.page.get_by_role("button", name="Upload Resume").first

    @property
    def resume_link_input(self):
        return self.page.get_by_label("Resume link").first

    @property
    def resume_modal_upload_btn(self):
        return self.page.get_by_role("button", name="Upload", exact=True).last
