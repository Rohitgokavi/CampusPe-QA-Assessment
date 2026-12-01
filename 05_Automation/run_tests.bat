@echo off
setlocal
cd /d "%~dp0"
if not exist reports\screenshots mkdir reports\screenshots
echo Running CampusPe Playwright Automation Suite (Regression + Known Bug Checks)...
python -m pytest --headed %*
echo.
echo Report generated at: %cd%\reports\automation_report.html
endlocal
