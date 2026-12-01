"""Pytest fixtures, browser lifecycle, and automatic screenshot-on-failure hooks."""

import os
import re
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

DEFAULT_BASE_URL = "https://preprod-5927.campuspe.com"
REPORTS_DIR = Path(__file__).parent / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"


def pytest_addoption(parser):
    parser.addoption(
        "--base-url",
        action="store",
        default=DEFAULT_BASE_URL,
        help="Target CampusPe base URL (default: preprod)",
    )
    parser.addoption(
        "--browser-channel",
        action="store",
        default="",
        help="Optional browser channel: chrome, msedge, or blank for bundled Chromium",
    )
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run browser in headed (visible UI) mode",
    )


@pytest.fixture(scope="session")
def base_url(request):
    return request.config.getoption("--base-url").rstrip("/")


@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as p:
        yield p


@pytest.fixture(scope="session")
def browser(playwright_instance, request):
    channel = request.config.getoption("--browser-channel").strip() or None
    headed = request.config.getoption("--headed")
    launch_kwargs = {"headless": not headed}
    if channel:
        launch_kwargs["channel"] = channel
    browser = playwright_instance.chromium.launch(**launch_kwargs)
    yield browser
    browser.close()


@pytest.fixture
def context(browser):
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    yield ctx
    ctx.close()


@pytest.fixture
def page(context, request):
    pg = context.new_page()
    pg.set_default_timeout(15000)
    yield pg
    pg.close()


@pytest.fixture
def mobile_page(browser):
    ctx = browser.new_context(viewport={"width": 375, "height": 812})
    pg = ctx.new_page()
    pg.set_default_timeout(15000)
    yield pg
    ctx.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a full screenshot whenever any test fails during call/setup."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        target_page = item.funcargs.get("page") or item.funcargs.get("mobile_page")
        if target_page and not target_page.is_closed():
            SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
            safe_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)
            shot_path = SCREENSHOTS_DIR / f"FAIL_{safe_name}.png"
            try:
                target_page.screenshot(path=str(shot_path), full_page=False)
                # Attach screenshot to pytest-html report if plugin is active
                pytest_html = item.config.pluginmanager.getplugin("html")
                if pytest_html is not None:
                    extra = getattr(report, "extras", [])
                    rel_path = os.path.relpath(shot_path, REPORTS_DIR)
                    extra.append(pytest_html.extras.image(rel_path))
                    report.extras = extra
            except Exception:
                pass
