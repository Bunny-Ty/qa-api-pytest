# Toolshop API tests
 
[![API tests](https://github.com/Bunny-Ty/qa-api-pytest/actions/workflows/api-tests.yml/badge.svg)](https://github.com/Bunny-Ty/qa-api-pytest/actions/workflows/api-tests.yml)
 
Automated API tests for [Toolshop](https://github.com/testsmith-io/practice-software-testing), an open-source web shop built for testing practice. The suite uses pytest and requests, and validates responses against the OpenAPI document served by the application.
 
**[Latest test report](https://bunny-ty.github.io/qa-api-pytest/)**
 
## Results
 
| Item | Result |
|---|---|
| API operations in scope | 88 |
| Test cases | 352 |
| Automated tests | 462: 392 passed, 70 expected failures |
| Confirmed defects | 54: 30 Major, 24 Minor |
 
A test that hits a confirmed defect is marked `xfail`, so the run stays green while the defect remains visible in the report.
 
## What is tested
 
- Valid requests for each API area
- Response bodies checked against the OpenAPI schema, plus required fields that the schema does not declare
- Access control: anonymous, customer, another customer and admin
- Invalid, missing and boundary input
 
## Defects found
 
All defects are listed in the [bug report index](docs/bug-reports/README.md). Some examples:
 
| ID | Finding |
|---|---|
| [FND-12](docs/bug-reports/FND-12.md) | A customer can search all users and receives their personal data |
| [FND-13](docs/bug-reports/FND-13.md) | Changing the email to one already in use returns the raw SQL error |
| [FND-26](docs/bug-reports/FND-26.md) | An unknown cart id returns 404 but an invoice is still saved |
| [FND-31](docs/bug-reports/FND-31.md) | A customer can download the PDF of another customer's invoice |
| [FND-45](docs/bug-reports/FND-45.md) | A customer can add a spec to a product |
 
## Documents
 
- [Test plan](docs/test-plan/test-plan.md)
- [Test cases](docs/test-cases/test-cases.md)
- [Bug reports](docs/bug-reports/README.md)
 
## Project structure
 
```text
api/              API client and schema validation
tests/            pytest tests, one file per API area
docs/             test plan, test cases and bug reports
report-config/    Allure report categories
.github/          GitHub Actions workflow
```
 
## How to run
 
You need Git, Docker Desktop and Python 3.14. The commands below are for Windows `cmd`.
 
### 1. Start Toolshop
 
The tests were written against one fixed Toolshop commit.
 
```bat
git clone https://github.com/testsmith-io/practice-software-testing.git toolshop-app
cd toolshop-app
git checkout 296d0fb21366e36fa8feab0b1f1c6127ca1fe004
set SPRINT=sprint5
docker compose -f docker-compose.prod.yml up -d mariadb laravel-api web
```
 
Wait until the database is ready, then seed it:
 
```bat
docker compose -f docker-compose.prod.yml exec -T laravel-api sh -c "php artisan migrate:fresh --seed --force && php artisan invoice:remove && php artisan queue:clear --force && php artisan cache:clear"
```
 
The API is ready when http://localhost:8091/status responds.
 
### 2. Install the tests
 
```bat
cd ..
git clone https://github.com/Bunny-Ty/qa-api-pytest.git
cd qa-api-pytest
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
 
### 3. Set the environment variables
 
Tests that need these variables are skipped when they are not set.
 
| Variable | Purpose |
|---|---|
| `TOOLSHOP_ADMIN_EMAIL` | Email of the seeded Toolshop admin account |
| `TOOLSHOP_ADMIN_PASSWORD` | Password of that account |
| `TOOLSHOP_PDF_COMMAND` | Command that generates invoice PDFs |
| `TOOLSHOP_CACHE_COMMAND` | Command that clears the application cache |
 
The admin account is described in the Toolshop documentation. The two commands, with `toolshop-app` next to this project:
 
```bat
set TOOLSHOP_PDF_COMMAND=docker compose -f ..\toolshop-app\docker-compose.prod.yml exec -T laravel-api sh -c "php artisan queue:clear --force; php artisan invoice:generate; php artisan queue:work --stop-when-empty"
set TOOLSHOP_CACHE_COMMAND=docker compose -f ..\toolshop-app\docker-compose.prod.yml exec -T laravel-api php artisan cache:clear
```
 
### 4. Run
 
```bat
pytest
```
 
To see the real failure behind an expected failure, add `--runxfail`.
 
The tests only run against a local application: the API client rejects any host other than `localhost` and `127.0.0.1`.
 
## Continuous integration
 
On each push to `main`, [GitHub Actions](.github/workflows/api-tests.yml) starts Toolshop in Docker, seeds the database, runs the tests and publishes the Allure report to GitHub Pages.
 