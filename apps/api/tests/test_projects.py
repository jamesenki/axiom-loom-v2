"""
Tests for project endpoints
"""
import pytest
from app.models.project import Project


def test_create_project(client, auth_headers, test_user):
    """Test project creation"""
    response = client.post(
        "/api/v1/projects/",
        headers=auth_headers,
        json={
            "name": "Test Vehicle API",
            "description": "A test project",
            "requirements": "Build a vehicle diagnostics API",
            "domain": "automotive",
            "source_type": "requirements",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Vehicle API"
    assert data["domain"] == "automotive"
    assert "id" in data


def test_list_projects(client, auth_headers, test_user, db_session):
    """Test listing user's projects"""
    # Create test projects
    project1 = Project(
        name="Project 1",
        requirements="Requirements 1",
        domain="automotive",
        source_type="requirements",
        owner_id=test_user.id,
    )
    project2 = Project(
        name="Project 2",
        requirements="Requirements 2",
        domain="iot",
        source_type="requirements",
        owner_id=test_user.id,
    )
    db_session.add(project1)
    db_session.add(project2)
    db_session.commit()

    response = client.get("/api/v1/projects/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["name"] in ["Project 1", "Project 2"]


def test_get_project_by_id(client, auth_headers, test_user, db_session):
    """Test getting a specific project"""
    project = Project(
        name="Test Project",
        requirements="Test requirements",
        domain="automotive",
        source_type="requirements",
        owner_id=test_user.id,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)

    response = client.get(f"/api/v1/projects/{project.id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == project.id
    assert data["name"] == "Test Project"


def test_get_nonexistent_project(client, auth_headers):
    """Test getting a project that doesn't exist"""
    response = client.get(
        "/api/v1/projects/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_update_project(client, auth_headers, test_user, db_session):
    """Test updating a project"""
    project = Project(
        name="Original Name",
        requirements="Original requirements",
        domain="automotive",
        source_type="requirements",
        owner_id=test_user.id,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)

    response = client.put(
        f"/api/v1/projects/{project.id}",
        headers=auth_headers,
        json={
            "name": "Updated Name",
            "description": "Updated description",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["description"] == "Updated description"


def test_delete_project(client, auth_headers, test_user, db_session):
    """Test deleting a project"""
    project = Project(
        name="To Be Deleted",
        requirements="Requirements",
        domain="automotive",
        source_type="requirements",
        owner_id=test_user.id,
    )
    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)

    response = client.delete(f"/api/v1/projects/{project.id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify deletion
    response = client.get(f"/api/v1/projects/{project.id}", headers=auth_headers)
    assert response.status_code == 404


def test_create_project_unauthorized(client):
    """Test creating project without authentication"""
    response = client.post(
        "/api/v1/projects/",
        json={
            "name": "Test Project",
            "requirements": "Requirements",
            "domain": "automotive",
            "source_type": "requirements",
        },
    )
    assert response.status_code == 401
