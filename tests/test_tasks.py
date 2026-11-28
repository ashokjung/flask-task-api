import pytest

from app import create_app
from unittest.mock import patch
from tests.test_config import TestConfig

@pytest.fixture
def client():
    app = create_app(TestConfig)
    return app.test_client()

def test_healthz(client):
    response = client.get('/healthz')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}

def test_readyz(client):
    response = client.get('/readyz')
    assert response.status_code == 200
    assert response.get_json() == {'status': 'ok'}

def test_readyz_database_exception(client):

 with patch("app.db.session.execute") as mock_execute:
    mock_execute.side_effect = Exception("Database connection failed")
    response = client.get("/readyz")
    print(response.status_code)
    print(response.get_json())
    assert response.status_code == 503
    assert response.get_json() == {
        "status": "error",
        "message": "Database connection failed"
    }
    print(response.status_code)
    print(response.get_json())
    mock_execute.assert_called_once()

def test_list_tasks_empty(client):
    response = client.get('/api/v1/tasks')
    assert response.status_code == 200
    assert response.get_json() == []

def test_create_task(client):
    response = client.post('/api/v1/tasks', json={'title': 'Test Task'})
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'Test Task'
    assert 'id' in data

def test_create_task_invalid_title(client):
    response = client.post('/api/v1/tasks', json={'title': ''})
    assert response.status_code == 400
    assert response.get_json() == {'error': 'Title is required and must be between 1 and 200 characters'}

    long_title = 'a' * 201
    response = client.post('/api/v1/tasks', json={'title': long_title})
    assert response.status_code == 400
    assert response.get_json() == {'error': 'Title is required and must be between 1 and 200 characters'}

def test_create_task_missing_title(client):
    response = client.post('/api/v1/tasks', json={})
    assert response.status_code == 400
    assert response.get_json() == {'error': 'Title is required and must be between 1 and 200 characters'}

def test_create_task_whitespace_title(client):
    response = client.post('/api/v1/tasks', json={'title': '   '})
    assert response.status_code == 400
    assert response.get_json() == {'error': 'Title is required and must be between 1 and 200 characters'}

def test_list_tasks_after_creation(client):
    client.post('/api/v1/tasks', json={'title': 'Task 1'})
    client.post('/api/v1/tasks', json={'title': 'Task 2'})
    response = client.get('/api/v1/tasks')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 2
    assert data[0]['title'] == 'Task 1'
    assert data[1]['title'] == 'Task 2'

def test_create_task_with_extra_fields(client):
    response = client.post('/api/v1/tasks', json={'title': 'Task with extra fields', 'extra_field': 'ignored'})
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'Task with extra fields'
    assert 'extra_field' not in data