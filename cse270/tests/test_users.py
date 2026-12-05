from urllib.error import HTTPError
from urllib.request import urlopen

import pytest


def test_users_endpoint_accepts_qwerty_credentials():
    url = "http://127.0.0.1:8000/users/?username=admin&password=qwerty"

    with urlopen(url) as response:
        assert response.status == 200


def test_users_endpoint_rejects_admin_password():
    url = "http://127.0.0.1:8000/users/?username=admin&password=admin"

    with pytest.raises(HTTPError) as error:
        urlopen(url)

    assert error.value.code == 401