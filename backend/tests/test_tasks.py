from app.schemas.enums import TaskPriority, TaskStatus


def test_task_workflow(client, manager_user, member_user, project_setup):
    headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'manager@teamflow.local', 'password': 'manager12345'}).json()['access_token']}"
    }
    team_id = project_setup["team"].id

    create_resp = client.post(
        "/api/tasks",
        headers=headers,
        json={
            "team_id": team_id,
            "title": "Implement auth",
            "story_points": 5,
            "priority": TaskPriority.high.value,
            "assignee_id": member_user.id,
        },
    )
    assert create_resp.status_code == 201
    task = create_resp.json()
    assert task["status"] == TaskStatus.backlog.value

    status_resp = client.patch(
        f"/api/tasks/{task['id']}/status",
        headers=headers,
        json={"status": TaskStatus.todo.value},
    )
    assert status_resp.status_code == 200
    assert status_resp.json()["task"]["status"] == TaskStatus.todo.value

    member_headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'member@teamflow.local', 'password': 'member12345'}).json()['access_token']}"
    }
    status_resp = client.patch(
        f"/api/tasks/{task['id']}/status",
        headers=member_headers,
        json={"status": TaskStatus.in_progress.value},
    )
    assert status_resp.status_code == 200
    assert status_resp.json()["task"]["status"] == TaskStatus.in_progress.value


def test_member_forbidden_on_other_task(client, manager_user, member_user, other_member_user, project_setup):
    manager_headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'manager@teamflow.local', 'password': 'manager12345'}).json()['access_token']}"
    }
    create_resp = client.post(
        "/api/tasks",
        headers=manager_headers,
        json={
            "team_id": project_setup["team"].id,
            "title": "Other task",
            "assignee_id": other_member_user.id,
        },
    )
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    client.patch(
        f"/api/tasks/{task_id}/status",
        headers=manager_headers,
        json={"status": TaskStatus.todo.value},
    )

    member_headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'member@teamflow.local', 'password': 'member12345'}).json()['access_token']}"
    }
    response = client.patch(
        f"/api/tasks/{task_id}/status",
        headers=member_headers,
        json={"status": TaskStatus.in_progress.value},
    )
    assert response.status_code == 403


def test_invalid_status_transition(client, manager_user, member_user, project_setup):
    headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'manager@teamflow.local', 'password': 'manager12345'}).json()['access_token']}"
    }
    create_resp = client.post(
        "/api/tasks",
        headers=headers,
        json={
            "team_id": project_setup["team"].id,
            "title": "Blocked transition",
            "assignee_id": member_user.id,
        },
    )
    task_id = create_resp.json()["id"]

    response = client.patch(
        f"/api/tasks/{task_id}/status",
        headers=headers,
        json={"status": TaskStatus.done.value},
    )
    assert response.status_code == 422
