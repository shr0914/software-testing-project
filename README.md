## SWE30009 - Automated Testing with GitHub Actions
![Ubuntu Tests](../../actions/workflows/test-ubuntu.yml/badge.svg)
![Windows Tests](../../actions/workflows/test-windows.yml/badge.svg)

# Dessert Shop Web App with Automated UI Testing

![Ubuntu Tests](../../actions/workflows/test-ubuntu.yml/badge.svg)
![Windows Tests](../../actions/workflows/test-windows.yml/badge.svg)

A cashier web app for a dessert shop, plus a data-driven Selenium test suite that runs on Ubuntu and Windows through GitHub Actions. Built for SWE30009 Software Testing (High Distinction extension task, 2025).

## The web app

Cashiers enter how many of each item a customer orders. The bill updates as they type, adds 6% SST, and can apply a 50% discount for evening hours.

- 8 menu items with photos
- Live subtotal, tax and total in RM
- Evening discount toggle

![Dessert Shop Interface](menu_UI.png)

![Order Summary](order_summary.png)

## The tests

`shop_test.py` uses Selenium and Python's `unittest` to drive the app in headless Chrome, the way a cashier would:

1. Loads each test case from `test_cases.csv`
2. Enters the quantities and sets the discount toggle
3. Reads the subtotal, tax and total from the page and compares them with the expected values
4. Saves a full-page screenshot and a screenshot of the bill for every case
5. Writes a summary report to `reports/TEST_REPORT.md`

The test data lives in a CSV, so you can add a case without touching the code.

| # | Case | Discount | Expected total (RM) |
|---|------|----------|---------------------|
| 1 | No items ordered | No | 0.00 |
| 2 | Single item | No | 15.90 |
| 3 | Multiple items | No | 47.59 |
| 4 | Single item | Yes | 9.49 |
| 5 | Multiple items | Yes | 12.19 |
| 6 | Mixed order, large quantities | No | 109.50 |
| 7 | All items | Yes | 43.46 |
| 8 | All quantities zero | No | 0.00 |
| 9 | Maximum quantities (10 of each) | No | 869.20 |
| 10 | Higher-priced items | No | 60.74 |

All 10 cases pass on both platforms.

## Continuous integration

Two workflows in `.github/workflows/` run the same suite on `ubuntu-latest` and `windows-latest`. Each one:

1. Sets up Python 3.10 and installs Selenium
2. Installs stable Chrome
3. Serves the app with `python -m http.server 8000`
4. Runs the tests headless
5. Uploads the `reports/` folder (screenshots and report) as a build artifact, kept for 30 days

To run them: open the **Actions** tab, pick a workflow, then click **Run workflow**.

## Run locally

You need Python 3.10+ and Google Chrome. Selenium downloads the matching ChromeDriver automatically.

```bash
pip install -r requirements.txt

# Terminal 1: serve the app
python -m http.server 8000

# Terminal 2: run the tests
python shop_test.py
```

Screenshots and the report appear in `reports/`.

## Project structure

```
webapp.html          the dessert shop app (HTML, CSS, JavaScript)
images/              menu item photos
shop_test.py         Selenium test suite
test_cases.csv       test data: quantities, discount, expected totals
requirements.txt     Python dependencies
.github/workflows/   CI for Ubuntu and Windows
```

## Tech

HTML, CSS, JavaScript, Python, Selenium 4, unittest, GitHub Actions
