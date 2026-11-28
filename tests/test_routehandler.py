import pytest

from app import create_app
from werkzeug.exceptions import (
    BadRequest,
    Unauthorized,
    Forbidden,
    NotFound,
    MethodNotAllowed,
    RequestTimeout,
    Conflict,
    InternalServerError,
    NotImplemented,
    BadGateway,
    ServiceUnavailable,
    GatewayTimeout,
)


@pytest.fixture
def app():
    application = create_app()

    application.config.update({
        "TESTING": True,
        "PROPAGATE_EXCEPTIONS": False
    })

    exceptions = {
        400: BadRequest(),
        401: Unauthorized(),
        403: Forbidden(),
        404: NotFound(),
        405: MethodNotAllowed(valid_methods=["POST"]),
        408: RequestTimeout(),
        409: Conflict(),
        500: InternalServerError(),
        501: NotImplemented(),
        502: BadGateway(),
        503: ServiceUnavailable(),
        504: GatewayTimeout(),
    }

    # Register test-only endpoints for each HTTP error
    for status_code, exception in exceptions.items():

        def make_view(error):
            def trigger_error():
                raise error
            return trigger_error

        application.add_url_rule(
            f"/test-{status_code}",
            endpoint=f"test_error_{status_code}",
            view_func=make_view(exception),
            methods=["GET"]
        )

    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.mark.parametrize(
    "status_code, expected_response",
    [
        (
            400,
            {
                "error": "Bad Request",
                "message": "The server cannot process the request due to malformed syntax or invalid data."
            }
        ),
        (
            401,
            {
                "error": "Unauthorized",
                "message": "Authentication is missing or invalid; the user needs to log in"
            }
        ),
        (
            403,
            {
                "error": "Forbidden",
                "message": "The server knows who the user is, but they do not have permission to access the resource."
            }
        ),
        (
            404,
            {
                "error": "Not Found",
                "message": "The requested resource or URL does not exist on the server"
            }
        ),
        (
            405,
            {
                "error": "Method Not Allowed",
                "message": "The HTTP method used  is not supported for that URL."
            }
        ),
        (
            408,
            {
                "error": "Request Timeout",
                "message": "The server timed out waiting for the client to finish sending the request."
            }
        ),
        (
            409,
            {
                "error": "Conflict",
                "message": "The request conflicts with the current state of the server "
            }
        ),
        (
            500,
            {
                "error": "Internal Server Error",
                "message": "A generic catch-all error indicating an unexpected crash or bug on the server."
            }
        ),
        (
            501,
            {
                "error": "Not Implemented",
                "message": "The server does not support the functionality required to fulfill the request"
            }
        ),
        (
            502,
            {
                "error": "Bad Gateway",
                "message": "A server acting as a gateway or proxy received an invalid response from an upstream server."
            }
        ),
        (
            503,
            {
                "error": "Service Unavailable",
                "message": "The server is temporarily unable to handle the request"
            }
        ),
        (
            504,
            {
                "error": "Gateway Timeout",
                "message": "A server acting as a gateway or proxy did not receive a timely response from an upstream server."
            }
        ),
    ]
)
def test_error_handlers(client, status_code, expected_response):

    response = client.get(f"/test-{status_code}")

    assert response.status_code == status_code
    assert response.get_json() == expected_response