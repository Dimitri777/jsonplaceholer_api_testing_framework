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


class TestPostsGetAll:
    @pytest.mark.smoke
    def test_get_all_posts_status(self, client):
        resp = client.get("/posts")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_posts_returns_list(self, client):
        resp = client.get("/posts")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["posts"]

    @pytest.mark.schema
    def test_get_all_posts_schema(self, client):
        resp = client.get("/posts")
        data = resp.json()
        for post in data[:5]:
            assert_schema(post, "post")

    def test_get_all_posts_content_type(self, client):
        resp = client.get("/posts")
        assert_content_type_json(resp)

    def test_get_all_posts_response_time(self, client):
        resp = client.get("/posts")
        assert_response_time(resp, max_seconds=5.0)

    def test_posts_have_sequential_ids(self, client):
        resp = client.get("/posts")
        data = resp.json()
        ids = [p["id"] for p in data]
        assert ids == list(range(1, RESOURCE_COUNTS["posts"] + 1))

    def test_posts_userid_range(self, client):
        resp = client.get("/posts")
        data = resp.json()
        user_ids = {p["userId"] for p in data}
        assert user_ids == set(range(1, 11)), "Posts should belong to users 1-10"


class TestPostsGetById:
    @pytest.mark.smoke
    def test_get_post_by_id_status(self, client):
        resp = client.get("/posts/1")
        assert_status(resp, 200)

    @pytest.mark.smoke
    @pytest.mark.schema
    def test_get_post_by_id_schema(self, client):
        resp = client.get("/posts/1")
        data = assert_json_object(resp)
        assert_schema(data, "post")

    def test_get_post_by_id_correct_id(self, client):
        resp = client.get("/posts/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_post_last_id(self, client):
        resp = client.get(f"/posts/{RESOURCE_COUNTS['posts']}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == RESOURCE_COUNTS["posts"]

    def test_get_post_not_found(self, client):
        resp = client.get("/posts/9999")
        assert_status(resp, 404)

    def test_get_post_not_found_returns_empty_object(self, client):
        resp = client.get("/posts/9999")
        data = resp.json()
        assert data == {}

    @pytest.mark.parametrize("post_id", [1, 25, 50, 75, 100])
    def test_get_various_posts_by_id(self, client, post_id):
        resp = client.get(f"/posts/{post_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == post_id


class TestPostsFilter:
    @pytest.mark.filter
    def test_filter_posts_by_userid(self, client):
        resp = client.get("/posts", params={"userId": 1})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert all(p["userId"] == 1 for p in data), "All posts should belong to userId=1"

    @pytest.mark.filter
    def test_filter_posts_by_userid_count(self, client):
        resp = client.get("/posts", params={"userId": 1})
        data = resp.json()
        assert len(data) == 10, "User 1 should have 10 posts"

    @pytest.mark.filter
    def test_filter_posts_by_userid_no_results(self, client):
        resp = client.get("/posts", params={"userId": 999})
        assert_status(resp, 200)
        data = resp.json()
        assert data == [], "Unknown userId should return empty list"

    @pytest.mark.filter
    @pytest.mark.parametrize("user_id", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    def test_each_user_has_10_posts(self, client, user_id):
        resp = client.get("/posts", params={"userId": user_id})
        data = resp.json()
        assert len(data) == 10, f"User {user_id} should have exactly 10 posts"


class TestPostsCRUD:
    @pytest.mark.crud
    def test_create_post(self, client):
        payload = {"title": "Test Post", "body": "Test body content", "userId": 1}
        resp = client.post("/posts", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["title"] == payload["title"]
        assert data["body"] == payload["body"]
        assert data["userId"] == payload["userId"]
        assert "id" in data

    @pytest.mark.crud
    def test_create_post_has_new_id(self, client):
        payload = {"title": "Another Post", "body": "Body text", "userId": 2}
        resp = client.post("/posts", json=payload)
        data = resp.json()
        assert data["id"] == 101, "JSONPlaceholder returns id=101 for new post"

    @pytest.mark.crud
    def test_create_post_content_type(self, client):
        payload = {"title": "Test", "body": "Test", "userId": 1}
        resp = client.post("/posts", json=payload)
        assert_content_type_json(resp)

    @pytest.mark.crud
    def test_update_post_put(self, client):
        payload = {"id": 1, "title": "Updated Title", "body": "Updated body", "userId": 1}
        resp = client.put("/posts/1", json=payload)
        assert_status(resp, 200)
        data = assert_json_object(resp)
        assert data["title"] == "Updated Title"
        assert data["body"] == "Updated body"
        assert data["id"] == 1

    @pytest.mark.crud
    def test_update_post_patch(self, client):
        payload = {"title": "Patched Title"}
        resp = client.patch("/posts/1", json=payload)
        assert_status(resp, 200)
        data = assert_json_object(resp)
        assert data["title"] == "Patched Title"
        assert "body" in data, "PATCH should preserve other fields"

    @pytest.mark.crud
    def test_delete_post(self, client):
        resp = client.delete("/posts/1")
        assert_status(resp, 200)

    @pytest.mark.crud
    def test_delete_post_returns_empty_object(self, client):
        resp = client.delete("/posts/1")
        data = resp.json()
        assert data == {}
