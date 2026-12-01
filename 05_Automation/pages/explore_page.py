"""Page Object for Explore SEO directory pages (/explore, /explore/*)."""

from pages.base_page import BasePage


class ExplorePage(BasePage):
    """Encapsulates SEO directory listing pages and 404 fallback checks."""

    def load(self, subpath: str = ""):
        path = f"/explore{subpath}" if subpath else "/explore"
        return self.open(path)

    @property
    def heading(self):
        return self.page.locator("h1").first
