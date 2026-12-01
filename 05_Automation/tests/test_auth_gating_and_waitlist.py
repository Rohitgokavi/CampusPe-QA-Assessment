"""Scenario 5: Accessible auth gating, route protection, resume modal, and waitlist submission."""

import pytest
from playwright.sync_api import expect

from pages.auth_modal import AuthModal
from pages.jobs_page import JobsPage
from pages.waitlist_page import WaitlistPage


@pytest.mark.regression
def test_auto_apply_unauthenticated_opens_signup_gate_and_tracks(page, base_url):
    jobs = JobsPage(page, base_url)
    auth = AuthModal(page)
    jobs.load()

    auto_apply_btn = page.get_by_role("button", name="Auto Apply").first
    with page.expect_response(lambda r: "/api/jobs/live/track" in r.url and r.request.method == "POST") as track_resp:
        auto_apply_btn.click()

    assert track_resp.value.status in (200, 204)
    expect(auth.role_picker_heading).to_be_visible()


@pytest.mark.regression
@pytest.mark.parametrize("protected_path", ["/dashboard/", "/profile/", "/applications/", "/settings/"])
def test_protected_routes_do_not_expose_authenticated_data(page, base_url, protected_path):
    resp = page.request.get(f"{base_url}{protected_path}")
    assert resp.status in (401, 403, 404), f"Expected auth block or 404 on {protected_path}, got {resp.status}"


@pytest.mark.regression
def test_upload_resume_modal_url_validation_and_api_mismatch(page, base_url):
    jobs = JobsPage(page, base_url)
    jobs.load()

    jobs.upload_resume_btn.click()
    expect(jobs.resume_link_input).to_be_visible()
    expect(jobs.resume_modal_upload_btn).to_be_disabled()

    # Non-URL string triggers client-side validation message
    jobs.resume_link_input.fill("not-a-valid-url")
    jobs.resume_modal_upload_btn.click()
    expect(page.get_by_text("Paste a https:// link", exact=False).first).to_be_visible()

    # Direct PDF URL triggers HTTP 400 from /api/jobs/live/resume
    jobs.resume_link_input.fill("https://example.invalid/fake-resume.pdf")
    with page.expect_response(lambda r: "/api/jobs/live/resume" in r.url and r.request.method == "POST") as res_info:
        jobs.resume_modal_upload_btn.click()

    assert res_info.value.status == 400
    expect(page.get_by_text("Google Drive, Google Docs, Dropbox or OneDrive", exact=False).first).to_be_visible()


@pytest.mark.regression
def test_waitlist_spa_validation_and_synthetic_submit(page, base_url):
    waitlist = WaitlistPage(page, base_url)
    waitlist.open("/")
    page.get_by_role("button", name="Join Waitlist").first.click()
    page.wait_for_url("**/coming-soon/college**")

    # Invalid email check
    waitlist.submit_email("invalid@")
    expect(page.get_by_text("Enter a valid email address.", exact=False).first).to_be_visible()

    # Valid RFC 2606 synthetic email check
    with page.expect_response(lambda r: "/api/jobs/live/waitlist" in r.url and r.request.method == "POST") as wl_resp:
        waitlist.submit_email("qa.automation@example.invalid")

    assert wl_resp.value.status == 200
    expect(page.get_by_text("qa.automation@example.invalid", exact=False).first).to_be_visible()
