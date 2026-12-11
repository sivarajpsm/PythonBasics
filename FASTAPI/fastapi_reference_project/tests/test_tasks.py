"""Behavioral tests for the Task REST endpoints."""


def test_root_and_health(client):
    """The general endpoints should return successful responses."""
    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "healthy"


def test_task_crud_lifecycle(client):
    """Exercise create, read, full update, partial update, and delete in sequence."""
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Build a reference",
            "priority": 2,
        },
    )
    assert response.status_code == 201
    task_id = response.json()["id"]

    assert client.get(f"/api/v1/tasks/{task_id}").status_code == 200

    # PUT sends the complete editable representation.
    put = client.put(
        f"/api/v1/tasks/{task_id}",
        json={
            "title": "Learn FastAPI deeply",
            "description": "REST methods",
            "priority": 1,
            "completed": False,
        },
    )
    assert put.status_code == 200
    assert put.json()["priority"] == 1

    # PATCH changes only the supplied property.
    patch = client.patch(f"/api/v1/tasks/{task_id}", json={"completed": True})
    assert patch.status_code == 200
    assert patch.json()["completed"] is True

    assert client.delete(f"/api/v1/tasks/{task_id}").status_code == 204
    assert client.get(f"/api/v1/tasks/{task_id}").status_code == 404


def test_validation_and_not_found(client):
    """Invalid input returns 422 and a missing resource returns 404."""
    assert client.post(
        "/api/v1/tasks", json={"title": "", "priority": 99}
    ).status_code == 422
    assert client.get("/api/v1/tasks/9999").status_code == 404


def test_list_filters_and_search(client):
    """Query parameters filter the collection and search task titles."""
    client.post("/api/v1/tasks", json={"title": "Read FastAPI docs"})
    client.post(
        "/api/v1/tasks",
        json={"title": "Write tests", "completed": True},
    )
    assert len(client.get("/api/v1/tasks?completed=true").json()) == 1
    assert len(client.get("/api/v1/tasks?search=FastAPI").json()) == 1
