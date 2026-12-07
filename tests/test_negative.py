import pytest
from tests.conftest import *

@pytest.mark.parametrize("payload,expected_field", [
    ({"email": "a@b.com"}, "client_name"),
    ({"client_name": "A"}, "email"),
    ({"client_name": "", "email": "a@b.com"}, "client_name"),
    ({"client_name": "A", "email": "not-an-email"}, "email"),
    ({"client_name": "   ", "email": "a@b.com"}, "client_name"),
])
def test_validation_errors(client, payload, expected_field):
    resp = client.post("/api/v1/feedback", json=payload)
    assert resp.status_code == 422
    fields = [e["loc"][-1] for e in resp.json()["detail"]]
    assert expected_field in fields