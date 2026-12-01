"""Scenario 1: Homepage loading, navigation, SPA/SSR routing, and footer checks."""

import pytest
from playwright.sync_api import expect

from pages.explore_page import ExplorePage
from pages.home_page import HomePage


@pytest.mark.smoke
@pytest.mark.regression
def test_homepage_loads_and_renders_core_sections(page, base_url):
    home = HomePage(page, base_url)
    resp = home.load()

    assert resp is not None and resp.status == 200, f"Expected HTTP 200 on /, got {resp.status if resp else None}"
    assert "CampusPe" in page.title()
    expect(home.hero_heading).to_contain_text("Connect 10X Faster.")
    expect(home.nav_sign_in_btn).to_be_visible()
    expect(home.nav_sign_up_btn).to_be_visible()
    expect(home.explore_jobs_cta).to_be_visible()


@pytest.mark.smoke
@pytest.mark.regression
def test_navbar_and_hero_cta_navigate_to_jobs_and_waitlists(page, base_url):
    home = HomePage(page, base_url)
    home.load()

    # Header Jobs navigation
    home.nav_jobs_btn.click()
    page.wait_for_url("**/jobs**")
    expect(page.locator("h1", has_text="Job Search")).to_be_visible()

    # Hero College Join Waitlist SPA navigation
    home.load()
    home.join_waitlist_buttons.first.click()
    page.wait_for_url("**/coming-soon/college**")
    expect(page.locator("h1")).to_contain_text("Coming Soon")

    # Hero Hiring Join Waitlist SPA navigation
    home.load()
    home.join_waitlist_buttons.nth(1).click()
    page.wait_for_url("**/coming-soon/company**")
    expect(page.locator("h1")).to_contain_text("Get Notified")


@pytest.mark.regression
def test_privacy_and_explore_routes_return_200(page, base_url):
    explore = ExplorePage(page, base_url)
    resp_exp = explore.load()
    assert resp_exp is not None and resp_exp.status == 200
    expect(explore.heading).to_be_visible()

    resp_priv = explore.open("/privacy/")
    assert resp_priv is not None and resp_priv.status == 200
    expect(page.get_by_text("CAMPUSPE PRIVACY POLICY", exact=False).first).to_be_visible()


@pytest.mark.known_bug
def test_direct_coming_soon_college_route_should_not_return_404(page, base_url):
    """[BUG-003] Direct HTTP GET to SPA route /coming-soon/college returns raw HTTP 404 empty page."""
    resp = page.request.get(f"{base_url}/coming-soon/college")
    assert resp.status == 200, (
        f"[BUG-003] Direct GET /coming-soon/college returned HTTP {resp.status} "
        "with empty body instead of serving the React SPA."
    )
