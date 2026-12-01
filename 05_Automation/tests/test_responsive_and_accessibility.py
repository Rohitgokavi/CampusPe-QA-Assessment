"""Scenario 6: Responsive layouts (Desktop/Mobile) and baseline accessibility checks."""

import pytest
from playwright.sync_api import expect

from pages.explore_page import ExplorePage
from pages.home_page import HomePage
from pages.jobs_page import JobsPage


@pytest.mark.regression
def test_desktop_and_mobile_home_have_zero_overflow_and_a11y_basics(page, mobile_page, base_url):
    home_desk = HomePage(page, base_url)
    home_desk.load()
    assert not home_desk.has_horizontal_overflow()
    assert home_desk.get_lang() == "en"
    assert home_desk.count_missing_alt_images() == 0

    home_mob = HomePage(mobile_page, base_url)
    home_mob.load()
    assert not home_mob.has_horizontal_overflow()
    expect(home_mob.mobile_menu_btn).to_be_visible()
    home_mob.mobile_menu_btn.click()
    expect(mobile_page.get_by_role("button", name="Jobs").first).to_be_visible()

    exp_mob = ExplorePage(mobile_page, base_url)
    exp_mob.load()
    assert not exp_mob.has_horizontal_overflow()


@pytest.mark.known_bug
def test_mobile_jobs_upload_resume_not_occluded_by_fixed_bottom_bar(mobile_page, base_url):
    """[BUG-004] On 375x812 mobile viewport, fixed bottom AI search bar overlaps the Upload Resume CTA."""
    jobs_mob = JobsPage(mobile_page, base_url)
    jobs_mob.load()

    overlap_info = mobile_page.evaluate("""() => {
        const uploadBtn = Array.from(document.querySelectorAll('button')).find(b => /Upload Resume/i.test(b.innerText));
        const bar = document.querySelector('form')?.getBoundingClientRect();
        const ub = uploadBtn ? uploadBtn.getBoundingClientRect() : null;
        return {
            ubBottom: ub ? Math.round(ub.bottom) : null,
            barTop: bar ? Math.round(bar.top) : null,
            overlaps: (ub && bar) ? (ub.bottom > bar.top) : false,
        };
    }""")
    assert not overlap_info["overlaps"], (
        f"[BUG-004] Mobile Upload Resume CTA bottom ({overlap_info['ubBottom']}px) "
        f"is occluded by fixed bottom AI search bar top ({overlap_info['barTop']}px)."
    )
