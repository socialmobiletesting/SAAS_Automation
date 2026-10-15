# EMM Portal Automation Framework

Enterprise-grade test automation for the Mambo IoT EMM web portal, with
on-device validation via Appium. Pytest + Playwright (web) + Appium (mobile)
+ Page Object Model + Allure reporting + pytest-xdist parallelism.

## Setup

```bash
python -m venv .venv
. .venv/Scripts/activate       # Windows
pip install -r requirements.txt
playwright install chromium
cp .env.example .env           # fill in PORTAL_USERNAME / PORTAL_PASSWORD
```

For mobile tests, also run an Appium server (`appium`) and fill in the
`MOBILE_*` variables in `.env` plus `mobile/capabilities/android.json` /
`ios.json` once a device and EMM agent app build are available.

## Running tests

```bash
pytest -m smoke                                   # fast PR gate
pytest -m regression                              # full web regression
pytest -m mobile                                  # device-only checks (skips if no device)
pytest -m e2e                                      # web push -> device validation
pytest -n auto                                    # parallel, all markers
pytest -n auto --alluredir=reports/allure-results  # with Allure results
allure serve reports/allure-results                # view report (requires Allure CLI)
pytest -m regression > test_out1.log 2>&1
```

## Layout

- `config/` — single source of truth for env-driven settings (`.env`).
- `pages/` — Playwright Page Objects for the web portal.
- `mobile/` — Appium driver factory, capability files, and mobile Page Objects.
- `utils/` — logging and screenshot helpers shared by both layers.
- `tests/web`, `tests/mobile`, `tests/e2e` — grouped by what they exercise.
- `conftest.py` — fixtures + Allure/trace/screenshot-on-failure hooks.
- `azure-pipelines.yml` — PR smoke gate, nightly regression, mobile stage.

See the chat response for full design rationale, scalability notes, and
best practices.

## To generate allure report

allure generate reports/allure-results -o reports/allure-report --open
