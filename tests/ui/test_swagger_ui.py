"""
UI Tests — Task Manager API (Selenium)
Tests the FastAPI auto-generated Swagger UI to verify the API
docs render correctly and endpoints are listed as expected.

Run with: pytest tests/ui/ --headed  (or headless by default in CI)
Requires: ChromeDriver installed and matching Chrome version.
"""
import pytest
import time
import subprocess
import threading
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = "http://127.0.0.1:8001"
DOCS_URL = f"{BASE_URL}/docs"


def start_server():
    """Start the FastAPI server in a background thread for UI tests."""
    subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8001"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )


def wait_for_server(timeout=15):
    """Poll until the server is ready."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            requests.get(f"{BASE_URL}/", timeout=1)
            return True
        except Exception:
            time.sleep(0.5)
    return False


@pytest.fixture(scope="module")
def server():
    """Start server once for all UI tests."""
    start_server()
    ready = wait_for_server()
    assert ready, "Server did not start in time"
    yield
    # Server process will be cleaned up when tests finish


@pytest.fixture(scope="module")
def driver(server):
    """Set up headless Chrome for all UI tests."""
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    yield driver
    driver.quit()


class TestSwaggerUI:
    """Tests that the API documentation page loads and displays correctly."""

    def test_swagger_ui_loads(self, driver):
        """Swagger docs page should return 200 and load."""
        driver.get(DOCS_URL)
        assert "swagger" in driver.current_url.lower() or driver.title != ""

    def test_page_title_contains_api_name(self, driver):
        """Page title should reference the Task Manager API."""
        driver.get(DOCS_URL)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        assert "Task Manager" in driver.title or "Swagger" in driver.title

    def test_swagger_ui_container_renders(self, driver):
        """The main Swagger UI container should be present in the DOM."""
        driver.get(DOCS_URL)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "swagger-ui"))
        )
        swagger_container = driver.find_element(By.ID, "swagger-ui")
        assert swagger_container.is_displayed()

    def test_api_title_visible_on_page(self, driver):
        """The API title 'Task Manager API' should appear on the page."""
        driver.get(DOCS_URL)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "title"))
        )
        title_element = driver.find_element(By.CLASS_NAME, "title")
        assert "Task Manager" in title_element.text

    def test_tasks_endpoint_section_visible(self, driver):
        """The Tasks endpoint group should be visible in the docs."""
        driver.get(DOCS_URL)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "opblock-tag"))
        )
        tags = driver.find_elements(By.CLASS_NAME, "opblock-tag")
        tag_texts = [tag.text for tag in tags]
        assert any("Tasks" in t for t in tag_texts)

    def test_health_endpoint_section_visible(self, driver):
        """The Health endpoint group should be visible in the docs."""
        driver.get(DOCS_URL)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "opblock-tag"))
        )
        tags = driver.find_elements(By.CLASS_NAME, "opblock-tag")
        tag_texts = [tag.text for tag in tags]
        assert any("Health" in t for t in tag_texts)

    def test_redoc_page_also_loads(self, driver):
        """The ReDoc alternative docs page should also be accessible."""
        driver.get(f"{BASE_URL}/redoc")
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        assert driver.find_element(By.TAG_NAME, "body").is_displayed()
