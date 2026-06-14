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
    assert 75 <= data["backlog_health"]["percentage"] <= 90
    assert "backlog_health" in data
    assert "throughput" in data
    assert "cycle_time" in data
    assert "throughput_cycle_time" in data
    assert "cfd" in data
    assert "wip" in data
    assert "defect_density" in data
    assert "task_overview" in data
    assert data["task_overview"]["summary"]["total"] > 0


def test_velocity_history_planned_actual(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1},
        headers=headers,
    )
    assert response.status_code == 200
    history = response.json()["velocity"]["history"]
    assert len(history) == 7
    by_name = {item["sprint_name"]: item for item in history}
    assert by_name["Спринт 1"]["planned"] == 27
    assert by_name["Спринт 1"]["actual"] == 25
    assert by_name["Спринт 1"]["carry_over"] == 2
    assert by_name["Спринт 1"]["completed_pct"] == pytest.approx(92.6, abs=0.1)
    assert by_name["Спринт 1"]["avg_velocity"] == 25.0
    assert by_name["Спринт 2"]["planned"] == 12
    assert by_name["Спринт 2"]["actual"] == 12
    assert by_name["Спринт 2"]["carry_over"] == 0
    assert by_name["Спринт 7"]["planned"] == 18
    assert by_name["Спринт 7"]["actual"] == 18
    assert by_name["Спринт 3"]["actual"] == 34
    assert by_name["Спринт 3"]["planned"] == 54
    assert by_name["Спринт 3"]["carry_over"] == 20
    assert by_name["Спринт 6"]["carry_over"] == 0
    assert by_name["Спринт 6"]["completed_pct"] == pytest.approx(100.0, abs=0.1)
    assert [item["sprint_name"] for item in history] == [
        "Спринт 1",
        "Спринт 2",
        "Спринт 4",
        "Спринт 5",
        "Спринт 6",
        "Спринт 7",
        "Спринт 3",
    ]
    active = next(item for item in history if item["sprint_name"] == "Спринт 3")
    assert active["is_active"] is True
    assert active["start_date"] == "2026-05-29"
    assert all(item["start_date"] for item in history)


def test_dashboard_all_sprints_period_metrics(client, seed_db):
    """Без sprint_id период = все спринты проекта; throughput/cycle_time не нули."""
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["throughput"]["total"] > 0
    assert data["cycle_time"]["average_hours"] > 0
    assert data["defect_density"]["value"] is not None
    assert data["velocity"]["current"] == 34


def _cfd_has_variation(cfd: dict) -> bool:
    return any(len(set(values)) > 1 for values in cfd.get("series", {}).values())


def _line_has_nonzero(items: list[dict], key: str) -> bool:
    return any(item.get(key, 0) > 0 for item in items)


@pytest.mark.parametrize(
    "params",
    [
        {"project_id": 1},
        {"project_id": 1, "sprint_id": 3},
        {"project_id": 1, "team_id": 1, "sprint_id": 3},
        {"project_id": 1, "team_id": 2, "sprint_id": 3},
        {"project_id": 2},
        {"project_id": 2, "team_id": 3, "sprint_id": 9},
        {"project_id": 1, "from": "2026-05-01", "to": "2026-06-14"},
        {"project_id": 2, "from": "2026-05-01", "to": "2026-06-14"},
    ],
)
def test_dashboard_charts_have_data(client, seed_db, params):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get("/api/metrics/dashboard", params=params, headers=headers)
    assert response.status_code == 200
    data = response.json()

    assert data["velocity"]["history"]
    assert data["throughput"]["total"] > 0
    assert data["cycle_time"]["average_hours"] > 0
    assert data["throughput_cycle_time"]["history"]
    assert any(item["throughput"] > 0 for item in data["throughput_cycle_time"]["history"])
    assert _line_has_nonzero(data["cycle_time"]["by_period"], "hours")
    assert _line_has_nonzero(data["throughput"]["by_period"], "count")
    assert data["cfd"]["dates"]
    assert _cfd_has_variation(data["cfd"])

    if params.get("project_id") == 1:
        assert data["defect_density"]["value"] is not None
    if params.get("project_id") == 2:
        assert data["defect_density"]["defects_count"] >= 1

    if params.get("sprint_id") == 3:
        assert data["wip"]["current"] > 0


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
        "task_overview",
        "velocity",
        "backlog_health",
        "throughput",
        "cycle_time",
        "throughput_cycle_time",
        "cfd",
        "wip",
        "defect_density",
    ):
        assert key in data, f"missing metric: {key}"


def test_task_overview_sprint12(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "sprint_id": 3},
        headers=headers,
    )
    assert response.status_code == 200
    overview = response.json()["task_overview"]
    summary = overview["summary"]
    assert summary["total"] > 0
    assert summary["completed"] + summary["incomplete"] == summary["total"]
    assert summary["completed"] == 8
    assert len(overview["incomplete_by_team"]) >= 1
    assert len(overview["by_status"]) >= 2
    assert sum(item["count"] for item in overview["by_status"]) == summary["total"]
    assert len(overview["completion_trend"]) >= 1


def test_sprint_trend_charts_respect_date_range(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "from": "2026-06-01", "to": "2026-06-11"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["velocity"]["history"]) == 1
    assert data["velocity"]["history"][0]["sprint_name"] == "Спринт 3"
    assert len(data["throughput_cycle_time"]["history"]) == 1


def test_all_sprints_still_shows_seven_sprints(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1},
        headers=headers,
    )
    assert response.status_code == 200
    assert len(response.json()["velocity"]["history"]) == 7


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


def test_team_velocity_personas(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")

    backend = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "team_id": 1, "sprint_id": 3},
        headers=headers,
    )
    frontend = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "team_id": 2, "sprint_id": 3},
        headers=headers,
    )
    assert backend.status_code == 200
    assert frontend.status_code == 200

    be_data = backend.json()
    fe_data = frontend.json()
    assert be_data["velocity"]["current"] == 21
    assert fe_data["velocity"]["current"] == 13
    assert be_data["velocity"]["current"] > fe_data["velocity"]["current"]

    be_by_name = {item["sprint_name"]: item for item in be_data["velocity"]["history"]}
    fe_by_name = {item["sprint_name"]: item for item in fe_data["velocity"]["history"]}
    assert len(be_by_name) == 1
    assert len(fe_by_name) == 1
    assert be_by_name["Спринт 3"]["actual"] == 21
    assert fe_by_name["Спринт 3"]["actual"] == 13


def test_team_cycle_time_and_quality_personas(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    params = {"project_id": 1, "sprint_id": 3}

    backend = client.get(
        "/api/metrics/dashboard",
        params={**params, "team_id": 1},
        headers=headers,
    ).json()
    frontend = client.get(
        "/api/metrics/dashboard",
        params={**params, "team_id": 2},
        headers=headers,
    ).json()

    assert backend["cycle_time"]["average_hours"] > frontend["cycle_time"]["average_hours"]
    assert backend["defect_density"]["defects_count"] > frontend["defect_density"]["defects_count"]
    assert backend["backlog_health"]["percentage"] > frontend["backlog_health"]["percentage"]


def test_velocity_history_single_sprint_filter(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "sprint_id": 2},
        headers=headers,
    )
    assert response.status_code == 200
    history = response.json()["velocity"]["history"]
    assert len(history) == 1
    assert history[0]["sprint_name"] == "Спринт 2"
    assert history[0]["planned"] == 12
    assert history[0]["actual"] == 12


def test_throughput_cycle_time_history(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1},
        headers=headers,
    )
    assert response.status_code == 200
    history = response.json()["throughput_cycle_time"]["history"]
    assert len(history) == 7
    by_name = {item["sprint_name"]: item for item in history}

    assert by_name["Спринт 1"]["throughput"] > 0
    assert by_name["Спринт 3"]["throughput"] > by_name["Спринт 1"]["throughput"]
    assert by_name["Спринт 1"]["p75_cycle_time_days"] is not None
    assert by_name["Спринт 3"]["p75_cycle_time_days"] is not None
    assert by_name["Спринт 1"]["p75_cycle_time_days"] > by_name["Спринт 3"]["p75_cycle_time_days"]
    assert by_name["Спринт 1"]["p75_cycle_time_days"] <= 7.0
    assert by_name["Спринт 3"]["p75_cycle_time_days"] <= 4.0
    assert by_name["Спринт 3"]["p75_cycle_time_rolling_4_days"] is not None
    assert by_name["Спринт 1"]["p75_cycle_time_rolling_4_days"] == by_name["Спринт 1"]["p75_cycle_time_days"]


def test_throughput_cycle_time_single_sprint_filter(client, seed_db):
    headers = auth_header(client, "admin@teamflow.local", "admin123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "sprint_id": 3},
        headers=headers,
    )
    assert response.status_code == 200
    history = response.json()["throughput_cycle_time"]["history"]
    assert len(history) == 1
    assert history[0]["sprint_name"] == "Спринт 3"
    assert history[0]["throughput"] > 0


def test_team_throughput_cycle_time_personas(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    params = {"project_id": 1, "sprint_id": 3}

    backend = client.get(
        "/api/metrics/dashboard",
        params={**params, "team_id": 1},
        headers=headers,
    ).json()
    frontend = client.get(
        "/api/metrics/dashboard",
        params={**params, "team_id": 2},
        headers=headers,
    ).json()

    be_s3 = next(i for i in backend["throughput_cycle_time"]["history"] if i["sprint_name"] == "Спринт 3")
    fe_s3 = next(i for i in frontend["throughput_cycle_time"]["history"] if i["sprint_name"] == "Спринт 3")
    assert be_s3["p75_cycle_time_days"] > fe_s3["p75_cycle_time_days"]


def test_backlog_health_null_when_no_backlog_tasks(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 1, "team_id": 2, "sprint_id": 1},
        headers=headers,
    )
    assert response.status_code == 200
    bh = response.json()["backlog_health"]
    assert bh["total_tasks"] == 0
    assert bh["percentage"] is None


def test_cycle_time_realistic_for_sprint1_teams(client, seed_db):
    headers = auth_header(client, "marina@teamflow.local", "manager123")
    params = {"project_id": 1, "sprint_id": 1}

    backend = client.get("/api/metrics/dashboard", params={**params, "team_id": 1}, headers=headers).json()
    frontend = client.get("/api/metrics/dashboard", params={**params, "team_id": 2}, headers=headers).json()
    all_teams = client.get("/api/metrics/dashboard", params=params, headers=headers).json()

    assert 48 <= backend["cycle_time"]["average_hours"] <= 130
    assert 36 <= frontend["cycle_time"]["average_hours"] <= 96
    assert backend["cycle_time"]["average_hours"] > frontend["cycle_time"]["average_hours"]
    assert min(backend["cycle_time"]["average_hours"], frontend["cycle_time"]["average_hours"]) <= all_teams[
        "cycle_time"
    ]["average_hours"] <= max(backend["cycle_time"]["average_hours"], frontend["cycle_time"]["average_hours"])


def test_ios_team_velocity_persona(client, seed_db):
    headers = auth_header(client, "ivan@teamflow.local", "manager123")
    response = client.get(
        "/api/metrics/dashboard",
        params={"project_id": 2, "team_id": 3, "sprint_id": 9},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["velocity"]["current"] == 5
    history = {item["sprint_name"]: item for item in data["velocity"]["history"]}
    assert len(history) == 1
    assert history["Sprint 4"]["actual"] == 5
