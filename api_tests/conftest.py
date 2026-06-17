import pytest
from api_client import APIClient


@pytest.fixture(scope="session")
def client():
    return APIClient()


@pytest.fixture(scope="session")
def first_post(client):
    resp = client.get("/posts/1")
    return resp.json()


@pytest.fixture(scope="session")
def first_user(client):
    resp = client.get("/users/1")
    return resp.json()


@pytest.fixture(scope="session")
def first_album(client):
    resp = client.get("/albums/1")
    return resp.json()
