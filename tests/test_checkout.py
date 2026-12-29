
def test_checkout_success():
    """Validate a successful checkout response."""
    response = {
        "status_code": 200,
        "message": "Checkout successful"
    }

    assert response["status_code"] == 200


def test_checkout_api_error():
    """Simulate a checkout API server error."""
    response = {
        "status_code": 500,
        "message": "Internal Server Error"
    }

    assert response["status_code"] == 200
