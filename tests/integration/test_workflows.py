"""
Integration Tests — Task Manager API
Tests complete end-to-end workflows across multiple API calls.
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
    tasks.clear()
    counter["id"] = 1
    yield
    tasks.clear()
    counter["id"] = 1


class TestTaskLifecycle:
    """Tests a full task lifecycle: create → read → update → complete → delete."""

    def test_full_task_lifecycle(self):
        # 1. Create
        create_resp = client.post("/tasks", json={
            "title": "Build automation framework",
            "description": "Pytest + Selenium + GitHub Actions",
            "priority": "high"
        })
        assert create_resp.status_code == 201
        task_id = create_resp.json()["id"]

        # 2. Read
        get_resp = client.get(f"/tasks/{task_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["title"] == "Build automation framework"
        assert get_resp.json()["completed"] is False

        # 3. Update
        update_resp = client.put(f"/tasks/{task_id}", json={"priority": "medium"})
        assert update_resp.json()["priority"] == "medium"

        # 4. Complete
        complete_resp = client.put(f"/tasks/{task_id}", json={"completed": True})
        assert complete_resp.json()["completed"] is True

        # 5. Delete
        delete_resp = client.delete(f"/tasks/{task_id}")
        assert delete_resp.status_code == 200

        # 6. Confirm deleted
        confirm_resp = client.get(f"/tasks/{task_id}")
        assert confirm_resp.status_code == 404

    def test_multiple_tasks_management(self):
        """Create multiple tasks, verify list, update one, delete one."""
        titles = ["Task Alpha", "Task Beta", "Task Gamma"]
        ids = []

        for title in titles:
            r = client.post("/tasks", json={"title": title})
            ids.append(r.json()["id"])

        # Verify all exist
        all_tasks = client.get("/tasks").json()
        assert len(all_tasks) == 3

        # Complete one
        client.put(f"/tasks/{ids[0]}", json={"completed": True})
        updated = client.get(f"/tasks/{ids[0]}").json()
        assert updated["completed"] is True

        # Delete one
        client.delete(f"/tasks/{ids[2]}")
        remaining = client.get("/tasks").json()
        assert len(remaining) == 2

    def test_priority_filtering_workflow(self):
        """Create tasks with different priorities and verify data integrity."""
        client.post("/tasks", json={"title": "Low task", "priority": "low"})
        client.post("/tasks", json={"title": "High task", "priority": "high"})
        client.post("/tasks", json={"title": "Medium task", "priority": "medium"})

        all_tasks = client.get("/tasks").json()
        priorities = [t["priority"] for t in all_tasks]
        assert "low" in priorities
        assert "high" in priorities
        assert "medium" in priorities

    def test_clear_and_restart(self):
        """Verify IDs reset after clearing all tasks."""
        client.post("/tasks", json={"title": "First batch"})
        client.post("/tasks", json={"title": "Second batch"})
        client.delete("/tasks")

        # Create new task — ID should reset to 1
        new_task = client.post("/tasks", json={"title": "Fresh start"})
        assert new_task.json()["id"] == 1

    def test_concurrent_updates_integrity(self):
        """Update multiple fields in sequence and verify no data corruption."""
        client.post("/tasks", json={"title": "Original", "priority": "low"})

        client.put("/tasks/1", json={"title": "Updated title"})
        client.put("/tasks/1", json={"priority": "high"})
        client.put("/tasks/1", json={"completed": True})

        final = client.get("/tasks/1").json()
        assert final["title"] == "Updated title"
        assert final["priority"] == "high"
        assert final["completed"] is True
