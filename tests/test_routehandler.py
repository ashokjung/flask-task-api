
import pytest
from app import create_app
from werkzeug.exceptions import BadRequest, Unauthorized


@pytest.fixture
def app():
    application = create_app()

    application.config.update({
        "TESTING": True,
        "PROPAGATE_EXCEPTIONS": False
    })

    # Test-only endpoints to trigger registered error handlers
    @application.route("/test-400")
    def test_400():
        raise BadRequest()

    @application.route("/test-401")
    def test_401():
        raise Unauthorized()

    return application


@pytest.fixture
def client(app):
    return app.test_client()


def test_bad_request_handler(client):
    response = client.get("/test-400")

    assert response.status_code == 400
    assert response.get_json() == {
        "error": "Internal Server Error",
        "message": "An unexpected error occurred"
    }


def test_unauthorized_handler(client):
    response = client.get("/test-401")

    assert response.status_code == 401
    assert response.get_json() == {
        "error": "Internal Server Error",
        "message": "An unexpected error occurred"
    }
