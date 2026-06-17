import pytest
from utils.validators import (
    assert_status,
    assert_json_list,
    assert_json_object,
    assert_schema,
    assert_content_type_json,
    assert_response_time,
)
from config import RESOURCE_COUNTS


class TestUsersGetAll:
    @pytest.mark.smoke
    def test_get_all_users_status(self, client):
        resp = client.get("/users")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_users_count(self, client):
        resp = client.get("/users")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["users"]

    @pytest.mark.schema
    def test_get_all_users_schema(self, client):
        resp = client.get("/users")
        data = resp.json()
        for user in data:
            assert_schema(user, "user")

    def test_get_all_users_content_type(self, client):
        resp = client.get("/users")
        assert_content_type_json(resp)

    def test_get_all_users_response_time(self, client):
        resp = client.get("/users")
        assert_response_time(resp, max_seconds=5.0)

    def test_users_have_unique_emails(self, client):
        resp = client.get("/users")
        data = resp.json()
        emails = [u["email"] for u in data]
        assert len(emails) == len(set(emails)), "User emails should be unique"

    def test_users_have_unique_usernames(self, client):
        resp = client.get("/users")
        data = resp.json()
        usernames = [u["username"] for u in data]
        assert len(usernames) == len(set(usernames)), "Usernames should be unique"

    def test_users_email_format(self, client):
        resp = client.get("/users")
        data = resp.json()
        for user in data:
            assert "@" in user["email"], f"Invalid email for user {user['id']}: {user['email']}"

    def test_users_have_address(self, client):
        resp = client.get("/users")
        data = resp.json()
        for user in data:
            addr = user["address"]
            assert "street" in addr
            assert "city" in addr
            assert "zipcode" in addr
            assert "geo" in addr
            assert "lat" in addr["geo"]
            assert "lng" in addr["geo"]

    def test_users_have_company(self, client):
        resp = client.get("/users")
        data = resp.json()
        for user in data:
            company = user["company"]
            assert "name" in company
            assert "catchPhrase" in company
            assert "bs" in company

    def test_users_geo_coordinates_are_strings(self, client):
        resp = client.get("/users")
        data = resp.json()
        for user in data:
            geo = user["address"]["geo"]
            assert isinstance(geo["lat"], str), f"User {user['id']} lat should be string"
            assert isinstance(geo["lng"], str), f"User {user['id']} lng should be string"


class TestUsersGetById:
    @pytest.mark.smoke
    def test_get_user_by_id(self, client):
        resp = client.get("/users/1")
        assert_status(resp, 200)

    @pytest.mark.schema
    def test_get_user_by_id_schema(self, client):
        resp = client.get("/users/1")
        data = assert_json_object(resp)
        assert_schema(data, "user")

    def test_get_user_correct_id(self, client):
        resp = client.get("/users/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_user_correct_name(self, client):
        resp = client.get("/users/1")
        data = resp.json()
        assert data["name"] == "Leanne Graham"
        assert data["username"] == "Bret"

    def test_get_user_not_found(self, client):
        resp = client.get("/users/9999")
        assert_status(resp, 404)

    @pytest.mark.parametrize("user_id", range(1, 11))
    def test_get_all_users_by_id(self, client, user_id):
        resp = client.get(f"/users/{user_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == user_id


class TestUsersFilter:
    @pytest.mark.filter
    def test_filter_users_by_username(self, client):
        resp = client.get("/users", params={"username": "Bret"})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert len(data) == 1
        assert data[0]["username"] == "Bret"

    @pytest.mark.filter
    def test_filter_users_by_email(self, client):
        resp = client.get("/users", params={"email": "Sincere@april.biz"})
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) == 1
        assert data[0]["email"] == "Sincere@april.biz"

    @pytest.mark.filter
    def test_filter_users_no_match(self, client):
        resp = client.get("/users", params={"username": "nonexistentuser"})
        assert_status(resp, 200)
        assert resp.json() == []


class TestUsersCRUD:
    @pytest.mark.crud
    def test_create_user(self, client):
        payload = {
            "name": "New Test User",
            "username": "testuser",
            "email": "testuser@example.com",
            "address": {
                "street": "123 Test St",
                "suite": "Apt 1",
                "city": "Test City",
                "zipcode": "12345",
                "geo": {"lat": "0.0000", "lng": "0.0000"},
            },
            "phone": "555-1234",
            "website": "test.com",
            "company": {
                "name": "Test Corp",
                "catchPhrase": "Testing is good",
                "bs": "automate all the things",
            },
        }
        resp = client.post("/users", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["name"] == payload["name"]
        assert data["username"] == payload["username"]
        assert "id" in data

    @pytest.mark.crud
    def test_update_user_patch(self, client):
        payload = {"name": "Updated Name"}
        resp = client.patch("/users/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["name"] == "Updated Name"

    @pytest.mark.crud
    def test_delete_user(self, client):
        resp = client.delete("/users/1")
        assert_status(resp, 200)
        assert resp.json() == {}
