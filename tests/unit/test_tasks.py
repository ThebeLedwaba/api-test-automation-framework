"""
Unit Tests — Task Manager API
Tests individual functions and model validation in isolation.
"""
import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../"))
from app.main import app, tasks, counter

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_state():
    """Reset in-memory store before each test."""
    tasks.clear()
    counter["id"] = 1
    yield
    tasks.clear()
    counter["id"] = 1


# --- Health Check ---
class TestHealthCheck:
    def test_health_returns_200(self):
        response = client.get("/")
        assert response.status_code == 200

    def test_health_returns_ok_status(self):
        response = client.get("/")
        assert response.json()["status"] == "ok"


# --- Task Creation ---
class TestCreateTask:
    def test_create_task_returns_201(self):
        response = client.post("/tasks", json={"title": "Write unit tests"})
        assert response.status_code == 201

    def test_create_task_returns_correct_title(self):
        response = client.post("/tasks", json={"title": "Write unit tests"})
        assert response.json()["title"] == "Write unit tests"

    def test_create_task_defaults_completed_to_false(self):
        response = client.post("/tasks", json={"title": "New task"})
        assert response.json()["completed"] is False

    def test_create_task_defaults_priority_to_medium(self):
        response = client.post("/tasks", json={"title": "New task"})
        assert response.json()["priority"] == "medium"

    def test_create_task_with_high_priority(self):
        response = client.post("/tasks", json={"title": "Urgent task", "priority": "high"})
        assert response.json()["priority"] == "high"

    def test_create_task_with_invalid_priority_returns_422(self):
        response = client.post("/tasks", json={"title": "Bad task", "priority": "urgent"})
        assert response.status_code == 422

    def test_create_task_with_empty_title_returns_422(self):
        response = client.post("/tasks", json={"title": "   "})
        assert response.status_code == 422

    def test_create_task_assigns_incremental_ids(self):
        r1 = client.post("/tasks", json={"title": "First"})
        r2 = client.post("/tasks", json={"title": "Second"})
        assert r1.json()["id"] == 1
        assert r2.json()["id"] == 2


# --- Get Tasks ---
class TestGetTasks:
    def test_get_all_tasks_empty_returns_empty_list(self):
        response = client.get("/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_all_tasks_returns_created_tasks(self):
        client.post("/tasks", json={"title": "Task A"})
        client.post("/tasks", json={"title": "Task B"})
        response = client.get("/tasks")
        assert len(response.json()) == 2

    def test_get_single_task_returns_correct_task(self):
        client.post("/tasks", json={"title": "Specific task"})
        response = client.get("/tasks/1")
        assert response.status_code == 200
        assert response.json()["title"] == "Specific task"

    def test_get_nonexistent_task_returns_404(self):
        response = client.get("/tasks/999")
        assert response.status_code == 404


# --- Update Tasks ---
class TestUpdateTask:
    def test_update_task_title(self):
        client.post("/tasks", json={"title": "Old title"})
        response = client.put("/tasks/1", json={"title": "New title"})
        assert response.json()["title"] == "New title"

    def test_mark_task_as_completed(self):
        client.post("/tasks", json={"title": "Finish this"})
        response = client.put("/tasks/1", json={"completed": True})
        assert response.json()["completed"] is True

    def test_update_nonexistent_task_returns_404(self):
        response = client.put("/tasks/999", json={"title": "Ghost"})
        assert response.status_code == 404

    def test_update_priority_to_invalid_value_returns_422(self):
        client.post("/tasks", json={"title": "Task"})
        response = client.put("/tasks/1", json={"priority": "critical"})
        assert response.status_code == 422


# --- Delete Tasks ---
class TestDeleteTask:
    def test_delete_task_returns_200(self):
        client.post("/tasks", json={"title": "Delete me"})
        response = client.delete("/tasks/1")
        assert response.status_code == 200

    def test_delete_task_removes_it(self):
        client.post("/tasks", json={"title": "Delete me"})
        client.delete("/tasks/1")
        response = client.get("/tasks/1")
        assert response.status_code == 404

    def test_delete_nonexistent_task_returns_404(self):
        response = client.delete("/tasks/999")
        assert response.status_code == 404

    def test_clear_all_tasks(self):
        client.post("/tasks", json={"title": "Task 1"})
        client.post("/tasks", json={"title": "Task 2"})
        client.delete("/tasks")
        response = client.get("/tasks")
        assert response.json() == []
