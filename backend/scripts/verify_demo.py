"""API checks for PRD §11.6 demo scenario (backend must be running on :8000)."""
from __future__ import annotations

import sys

import httpx

BASE = "http://127.0.0.1:8000/api"


def login(email: str, password: str) -> str:
    r = httpx.post(f"{BASE}/auth/login", json={"email": email, "password": password}, timeout=10)
    r.raise_for_status()
    return r.json()["access_token"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def main() -> int:
    errors: list[str] = []

    try:
        admin_token = login("admin@teamflow.local", "admin123")
        dash = httpx.get(
            f"{BASE}/metrics/dashboard",
            params={"project_id": 1, "sprint_id": 3},
            headers=auth_headers(admin_token),
            timeout=10,
        )
        if dash.status_code != 200:
            errors.append(f"admin dashboard: HTTP {dash.status_code}")
        else:
            data = dash.json()
            velocity = data.get("velocity", {}).get("current")
            backlog = data.get("backlog_health", {}).get("percentage")
            if velocity != 34:
                errors.append(f"velocity expected 34, got {velocity}")
            if backlog is None or not (80 <= backlog <= 90):
                errors.append(f"backlog_health expected ~85%%, got {backlog}")

        dmitry_login = httpx.post(
            f"{BASE}/auth/login",
            json={"email": "dmitry@teamflow.local", "password": "member123"},
            timeout=10,
        )
        dmitry_login.raise_for_status()
        dmitry_data = dmitry_login.json()
        dmitry_token = dmitry_data["access_token"]
        dmitry_id = dmitry_data["user"]["id"]
        tasks = httpx.get(
            f"{BASE}/tasks",
            params={"page_size": 100},
            headers=auth_headers(dmitry_token),
            timeout=10,
        )
        if tasks.status_code != 200:
            errors.append(f"dmitry tasks list: HTTP {tasks.status_code}")
        else:
            items = tasks.json().get("items", [])
            todo_task = next(
                (
                    t
                    for t in items
                    if t.get("status") == "todo" and t.get("assignee_id") == dmitry_id
                ),
                None,
            )
            if todo_task is None:
                errors.append("dmitry has no todo tasks assigned to him")
            else:
                patch = httpx.patch(
                    f"{BASE}/tasks/{todo_task['id']}/status",
                    json={"status": "in_progress"},
                    headers=auth_headers(dmitry_token),
                    timeout=10,
                )
                if patch.status_code != 200:
                    errors.append(f"task status patch: HTTP {patch.status_code}")

        marina_token = login("marina@teamflow.local", "manager123")
        export_ok = httpx.get(
            f"{BASE}/metrics/export",
            params={"format": "csv", "project_id": 1},
            headers=auth_headers(marina_token),
            timeout=10,
        )
        if export_ok.status_code != 200:
            errors.append(f"marina export: HTTP {export_ok.status_code}")
        elif "text/csv" not in export_ok.headers.get("content-type", ""):
            errors.append("marina export: not CSV content-type")

        export_forbidden = httpx.get(
            f"{BASE}/metrics/export",
            params={"format": "csv", "project_id": 1},
            headers=auth_headers(dmitry_token),
            timeout=10,
        )
        if export_forbidden.status_code != 403:
            errors.append(f"dmitry export expected 403, got {export_forbidden.status_code}")

    except httpx.ConnectError:
        print("[FAIL] Backend not running. Start: dev.cmd backend")
        return 1
    except Exception as exc:  # noqa: BLE001
        errors.append(str(exc))

    if errors:
        print("[FAIL] Demo API checks:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("[OK] Demo API checks passed (admin dashboard, dmitry tasks, marina export, dmitry 403)")
    print("     Browser: open frontend URL, repeat login steps from README Demo Scenario")
    return 0


if __name__ == "__main__":
    sys.exit(main())
