"""Base Page Object containing shared navigation and DOM inspection helpers."""

from playwright.sync_api import Page


class BasePage:
    """Shared base wrapper around Playwright's Page object."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/", wait_until: str = "networkidle"):
        """Navigate to a relative path and return the HTTP Response."""
        target = f"{self.base_url}{path}" if path.startswith("/") else f"{self.base_url}/{path}"
        return self.page.goto(target, wait_until=wait_until, timeout=30000)

    def has_horizontal_overflow(self) -> bool:
        """Return True if document scrollWidth exceeds clientWidth."""
        return bool(
            self.page.evaluate(
                "() => document.documentElement.scrollWidth > document.documentElement.clientWidth"
            )
        )

    def get_lang(self) -> str:
        """Return <html lang> attribute value."""
        return self.page.evaluate("() => document.documentElement.getAttribute('lang') || ''")

    def count_missing_alt_images(self) -> int:
        """Return count of <img> elements missing an alt attribute."""
        return int(
            self.page.evaluate("() => Array.from(document.querySelectorAll('img')).filter(i => !i.hasAttribute('alt')).length")
        )
