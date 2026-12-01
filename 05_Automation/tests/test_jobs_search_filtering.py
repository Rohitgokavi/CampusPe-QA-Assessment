"""Scenario 4: Live Jobs search, multi-filters, pagination, drawer, and AI search checks."""

import pytest
from playwright.sync_api import expect

from pages.jobs_page import JobsPage


@pytest.mark.smoke
@pytest.mark.regression
def test_jobs_initial_load_and_pagination(page, base_url):
    jobs = JobsPage(page, base_url)
    resp = jobs.load()
    assert resp is not None and resp.status == 200
    expect(jobs.page_heading).to_be_visible()

    initial_total = jobs.get_total_count_number()
    assert initial_total > 1000
    assert jobs.job_cards_view_details.count() == 20

    jobs.load_more_btn.click()
    page.wait_for_timeout(1200)
    assert jobs.job_cards_view_details.count() >= 40


@pytest.mark.regression
def test_job_type_pills_region_toggle_and_location_empty_state(page, base_url):
    jobs = JobsPage(page, base_url)
    jobs.load()

    india_total = jobs.get_total_count_number()
    jobs.select_region("Worldwide")
    worldwide_total = jobs.get_total_count_number()
    assert worldwide_total > india_total

    jobs.select_region("India")
    jobs.click_job_type_pill("Internship")
    internship_total = jobs.get_total_count_number()
    assert 0 < internship_total < india_total

    # Multi-select adds Freelance on top of Internship
    jobs.click_job_type_pill("Freelance")
    combined_total = jobs.get_total_count_number()
    assert combined_total > internship_total

    jobs.click_job_type_pill("All Types")
    assert jobs.get_total_count_number() == india_total

    # Nonexistent city triggers clean empty state and Clear filters recovers
    jobs.filter_location_city("ZzzNonexistentCity999")
    expect(page.get_by_text("No jobs match these filters", exact=False).first).to_be_visible()
    jobs.clear_filters_btn.click()
    page.wait_for_timeout(800)
    assert jobs.get_total_count_number() == india_total


@pytest.mark.regression
def test_job_details_drawer_deep_link_and_escape_close(page, base_url):
    jobs = JobsPage(page, base_url)
    jobs.load()

    jobs.job_cards_view_details.first.click()
    page.wait_for_url("**?job=**")
    expect(page.get_by_role("button", name="Auto Apply with CampusPe").first).to_be_visible()

    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    assert "?job=" not in page.url


@pytest.mark.regression
def test_ai_search_empty_state_and_xss_html_escaping(page, base_url):
    jobs = JobsPage(page, base_url)
    jobs.load()

    expect(jobs.ai_search_submit_btn).to_be_disabled()
    jobs.submit_ai_search("<b>QA_Test</b>")
    injected_bold_count = page.locator("b", has_text="QA_Test").count()
    assert injected_bold_count == 0, "Raw HTML tag rendered in DOM (XSS escaping failure)"


@pytest.mark.known_bug
def test_ai_search_react_internship_bangalore_returns_results(page, base_url):
    """[BUG-001] Natural student query 'React internship in Bangalore' returns 0 matches despite live Bengaluru & internship data."""
    jobs = JobsPage(page, base_url)
    jobs.load()
    jobs.submit_ai_search("React internship in Bangalore")

    total = jobs.get_total_count_number()
    assert total > 0, (
        "[BUG-001] Expected >0 matching jobs/fallback recommendations for 'React internship in Bangalore', "
        f"but got {total}."
    )


@pytest.mark.known_bug
def test_salary_filter_2_to_4_lpa_matches_bracket(page, base_url):
    """[BUG-002] Salary filter '2-4 LPA' returns a listing paying ₹0.8-1.5 LPA (below 2 LPA)."""
    jobs = JobsPage(page, base_url)
    jobs.load()
    with page.expect_response(lambda r: "/api/jobs/live" in r.url and "2-4" in r.url) as resp_info:
        jobs.select_dropdown_option("Salary", "2-4 LPA")

    payload = resp_info.value.json()
    returned_jobs = payload.get("data", {}).get("jobs", [])
    assert returned_jobs, "Expected at least one job for 2-4 LPA filter check"
    for item in returned_jobs:
        sal_lpa = item.get("salaryLpa")
        sal_max = item.get("salaryMax")
        assert (sal_lpa is not None and 2.0 <= sal_lpa <= 4.0) or (sal_max is not None and sal_max >= 2.0), (
            f"[BUG-002] Job '{item.get('title')}' has salary={item.get('salary')} (salaryLpa={sal_lpa}), "
            "outside the selected 2-4 LPA bracket."
        )
