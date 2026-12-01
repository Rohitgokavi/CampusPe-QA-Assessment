# CampusPe Pre-Production Playwright Automation Suite

Automated UI regression and defect-verification suite built with **Python + Playwright + Pytest** using the **Page Object Model (POM)** pattern against `https://preprod-5927.campuspe.com/`.

## Project Structure

```text
05_Automation/
├── pages/
│   ├── base_page.py          # Shared navigation, overflow, and accessibility helpers
│   ├── home_page.py          # Homepage (/), header, hero CTAs, and footer
│   ├── auth_modal.py         # Sign In, Forgot Password, Role Picker, Candidate Sign Up
│   ├── jobs_page.py          # Live job search (/jobs/), filters, drawer, AI search, resume modal
│   ├── waitlist_page.py      # /coming-soon/college and /coming-soon/company waitlists
│   └── explore_page.py       # /explore SEO directory pages
├── tests/
│   ├── test_homepage_navigation.py
│   ├── test_login_validation.py
│   ├── test_registration_validation.py
│   ├── test_jobs_search_filtering.py
│   ├── test_auth_gating_and_waitlist.py
│   └── test_responsive_and_accessibility.py
├── conftest.py               # Pytest options, fixtures, and screenshot-on-failure hook
├── pytest.ini                # Pytest discovery, HTML reporting, and test markers
├── requirements.txt          # Python dependencies
├── run_tests.bat             # Windows batch launcher
└── README.md
```

## Scope & Ethical Constraints

- **Automated scenarios covered:**
  1. Homepage loading, navigation, SPA/SSR routing, and footer links
  2. Sign In and Forgot Password negative/validation workflows
  3. Registration Role Picker and Candidate Sign Up boundary/validation rules
  4. Live Jobs search, filters, pagination, job drawer, and AI search bar
  5. Accessible auth gating (`Auto Apply` -> Sign Up modal), protected route verification, `Upload Resume` URL validation, and Waitlist submission
  6. Desktop (`1440x900`) / Mobile (`375x812`) responsiveness and accessibility checks
- **Intentionally NOT automated:** Post-login Student Dashboard, Profile editing, Application Tracker, College Portal, and Employer Portal are inaccessible without authorized/verified accounts or gated behind Coming Soon waitlists, and are explicitly documented as `BLOCKED` in the QA reports.

## Windows Setup Instructions

1. **Prerequisites:** Python 3.11+ installed on Windows.
2. Open PowerShell or Command Prompt in `05_Automation\`:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   python -m playwright install chromium
   ```

## Running Tests on Windows

> **Note on Pre-Production WAF:** CampusPe's CloudFront distribution blocks `HeadlessChrome` requests to `/explore` and `/api/jobs/live` (`HTTP 403`). Use `--headed` (included automatically in `run_tests.bat`) when running against `preprod-5927.campuspe.com`.

- **Run full suite (Regression + Known Bug assertions, captures failure screenshots):**
  ```powershell
  python -m pytest --headed
  ```
  Or double-click / run `run_tests.bat`.

- **Run only passing regression/smoke suite (excluding confirmed open bugs):**
  ```powershell
  python -m pytest --headed -m "not known_bug"
  ```

- **Run cross-browser using installed Microsoft Edge or Google Chrome:**
  ```powershell
  python -m pytest --browser-channel msedge
  python -m pytest --browser-channel chrome
  ```

- **Run in headed mode (watch browser live):**
  ```powershell
  python -m pytest --headed
  ```

## Outputs & Artifacts

- **Self-contained HTML Execution Report:** `reports/automation_report.html`
- **Failure Screenshots (captured automatically on test failure):** `reports/screenshots/FAIL_*.png`
