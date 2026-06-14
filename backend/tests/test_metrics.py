import pytest

from seed import (
    seed_defects,
    seed_projects_and_members,
    seed_sprints,
    seed_tasks,
    seed_teams,
    seed_users,
)
from tests.conftest import auth_header


@pytest.fixture
def seed_db(db):
    users = seed_users(db)
    seed_projects_and_members(db, users)
    seed_teams(db, users)
    seed_sprints(db)
    title_to_id = seed_tasks(db, users)
    seed_defects(db, title_to_id)
    db.commit()
    return users


def test_dashboard_velocity_sprint12(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "sprint_id": 3},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["velocity"]["current"] == 34
    assert data["filters"]["sprint_id"] == 3
    assert 80 <= data["backlog_health"]["percentage"] <= 90
    assert "backlog_health" in data
    assert "throughput" in data
    assert "cycle_time" in data
    assert "cfd" in data
    assert "wip" in data
    assert "defect_density" in data


def test_dashboard_all_seven_metrics(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "sprint_id": 3},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    for key in (
        "velocity",
        "backlog_health",
        "throughput",
        "cycle_time",
        "cfd",
        "wip",
        "defect_density",
    ):
        assert key in data, f"missing metric: {key}"


def test_member_export_forbidden(client, seed_db):
    headers = auth_header(client, "dmitry@teamflow.local", "member123")
    response = client.get(
        "/api/metrics/export",
        params={"format": "csv", "project_id": 1},
        headers=headers,
    )
    assert response.status_code == 403


def test_manager_export_csv(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/export",
        params={"format": "csv", "project_id": 1, "sprint_id": 3},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "attachment" in response.headers.get("content-disposition", "")
    first_line = response.text.splitlines()[0]
    assert first_line == "metric_name,value,unit,period,generated_at"


def test_member_dashboard_project_access(client, seed_db):
    headers = auth_header(client, "dmitry@teamflow.local", "member123")
    ok = client.get("/api/metrics/dashboard", params={"project_id": 1}, headers=headers)
    assert ok.status_code == 200

    denied = client.get("/api/metrics/dashboard", params={"project_id": 2}, headers=headers)
    assert denied.status_code == 404
