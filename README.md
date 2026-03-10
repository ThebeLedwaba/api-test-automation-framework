# API Test Automation Framework

![CI Pipeline](https://github.com/ThebeLedwaba/api-test-automation-framework/actions/workflows/ci.yml/badge.svg)
![Coverage](https://img.shields.io/badge/coverage-80%25+-brightgreen)
![Python](https://img.shields.io/badge/python-3.11-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi)
![Selenium](https://img.shields.io/badge/Selenium-4.21-43B02A?logo=selenium)
![License](https://img.shields.io/badge/license-MIT-blue)

A production-style test automation framework built around a **Task Manager REST API**. Demonstrates backend development, unit testing, integration testing, Selenium UI testing, and CI/CD pipeline automation — all in a single project.

---

## Project Structure

```
api-test-automation-framework/
├── app/
│   └── main.py                  # FastAPI application
├── tests/
│   ├── unit/
│   │   └── test_tasks.py        # Unit tests (isolated, fast)
│   ├── integration/
│   │   └── test_workflows.py    # Integration tests (end-to-end flows)
│   └── ui/
│       └── test_swagger_ui.py   # Selenium UI tests (browser-based)
├── .github/
│   └── workflows/
│       └── ci.yml               # GitHub Actions CI/CD pipeline
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI + Pydantic |
| Unit & Integration Tests | Pytest + pytest-cov |
| UI Tests | Selenium WebDriver + ChromeDriver |
| CI/CD Pipeline | GitHub Actions |
| Code Quality | flake8 + black |
| Coverage Reporting | Codecov |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/tasks` | Get all tasks |
| GET | `/tasks/{id}` | Get single task |
| POST | `/tasks` | Create new task |
| PUT | `/tasks/{id}` | Update task |
| DELETE | `/tasks/{id}` | Delete task |
| DELETE | `/tasks` | Clear all tasks |

---

## Getting Started

### Prerequisites
- Python 3.11+
- Google Chrome + ChromeDriver (for UI tests)

### Installation

```bash
# Clone the repo
git clone https://github.com/ThebeLedwaba/api-test-automation-framework.git
cd api-test-automation-framework

# Install dependencies
pip install -r requirements.txt
```

### Run the API

```bash
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

---

## Running Tests

### Run all tests
```bash
pytest
```

### Run unit tests only
```bash
pytest tests/unit/ -v
```

### Run integration tests only
```bash
pytest tests/integration/ -v
```

### Run UI tests only (requires Chrome)
```bash
pytest tests/ui/ -v
```

### Run with coverage report
```bash
pytest tests/unit/ tests/integration/ --cov=app --cov-report=term-missing
```

---

## CI/CD Pipeline

Every push to `main` or `develop` automatically triggers three parallel jobs:

```
Push to GitHub
      │
      ▼
┌─────────────────────────────────────────┐
│  Job 1: Unit & Integration Tests        │
│  - Runs all Pytest tests                │
│  - Enforces 80% coverage minimum        │
│  - Uploads coverage to Codecov          │
└─────────────────────────────────────────┘
      │ (on success)
      ▼
┌─────────────────────────────────────────┐
│  Job 2: Selenium UI Tests               │
│  - Spins up Chrome headless             │
│  - Starts API server                    │
│  - Runs browser-based tests             │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Job 3: Code Quality (parallel)         │
│  - flake8 linting                       │
│  - black formatting check               │
└─────────────────────────────────────────┘
```

---

## Test Coverage

| Module | Statements | Coverage |
|---|---|---|
| `app/main.py` | 52 | 80%+ |

---

## Author

**Thebe Ledwaba** — Software Engineer | Johannesburg, South Africa

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-blue?style=flat&logo=linkedin)](https://linkedin.com/in/thebe-ledwaba)
[![Portfolio](https://img.shields.io/badge/Portfolio-Visit-blue?style=flat&logo=react)](https://thebeledwabawebsite.netlify.app)
[![GitHub](https://img.shields.io/badge/GitHub-ThebeLedwaba-black?style=flat&logo=github)](https://github.com/ThebeLedwaba)
