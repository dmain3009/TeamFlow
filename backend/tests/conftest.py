import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models.models import Project, ProjectMember, Sprint, Task, Team, User
from app.schemas.enums import ProjectMemberRole, SprintStatus, TaskPriority, TaskStatus, UserRole

TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture
def db():
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db):
    user = User(
        email="admin@teamflow.local",
        full_name="Test Admin",
        role=UserRole.admin,
        password_hash=hash_password("admin12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def manager_user(db):
    user = User(
        email="manager@teamflow.local",
        full_name="Test Manager",
        role=UserRole.manager,
        password_hash=hash_password("manager12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def member_user(db):
    user = User(
        email="member@teamflow.local",
        full_name="Test Member",
        role=UserRole.member,
        password_hash=hash_password("member12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def other_member_user(db):
    user = User(
        email="other@teamflow.local",
        full_name="Other Member",
        role=UserRole.member,
        password_hash=hash_password("member12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def project_setup(db, manager_user, member_user):
    project = Project(name="Test Project", description="Demo")
    db.add(project)
    db.flush()

    db.add(
        ProjectMember(
            project_id=project.id,
            user_id=manager_user.id,
            role=ProjectMemberRole.manager,
        )
    )
    db.add(
        ProjectMember(
            project_id=project.id,
            user_id=member_user.id,
            role=ProjectMemberRole.member,
        )
    )

    team = Team(project_id=project.id, name="Backend Team")
    db.add(team)
    db.flush()

    from datetime import date, timedelta

    sprint = Sprint(
        project_id=project.id,
        name="Sprint 1",
        start_date=date.today(),
        end_date=date.today() + timedelta(days=14),
        status=SprintStatus.planned,
    )
    db.add(sprint)
    db.commit()
    db.refresh(project)
    db.refresh(team)
    db.refresh(sprint)
    return {"project": project, "team": team, "sprint": sprint}


def auth_header(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
