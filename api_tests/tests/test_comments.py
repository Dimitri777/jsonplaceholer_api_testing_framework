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


class TestCommentsGetAll:
    @pytest.mark.smoke
    def test_get_all_comments_status(self, client):
        resp = client.get("/comments")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_comments_count(self, client):
        resp = client.get("/comments")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["comments"]

    @pytest.mark.schema
    def test_get_all_comments_schema(self, client):
        resp = client.get("/comments")
        data = resp.json()
        for comment in data[:5]:
            assert_schema(comment, "comment")

    def test_get_all_comments_content_type(self, client):
        resp = client.get("/comments")
        assert_content_type_json(resp)

    def test_get_all_comments_response_time(self, client):
        resp = client.get("/comments")
        assert_response_time(resp, max_seconds=5.0)

    def test_comments_email_format(self, client):
        resp = client.get("/comments")
        data = resp.json()
        for comment in data[:20]:
            assert "@" in comment["email"], f"Invalid email: {comment['email']}"

    def test_comments_reference_valid_posts(self, client):
        resp = client.get("/comments")
        data = resp.json()
        post_ids = {c["postId"] for c in data}
        assert post_ids == set(range(1, 101)), "Comments should reference posts 1-100"


class TestCommentsGetById:
    @pytest.mark.smoke
    def test_get_comment_by_id(self, client):
        resp = client.get("/comments/1")
        assert_status(resp, 200)

    @pytest.mark.schema
    def test_get_comment_by_id_schema(self, client):
        resp = client.get("/comments/1")
        data = assert_json_object(resp)
        assert_schema(data, "comment")

    def test_get_comment_correct_id(self, client):
        resp = client.get("/comments/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_comment_not_found(self, client):
        resp = client.get("/comments/9999")
        assert_status(resp, 404)

    @pytest.mark.parametrize("comment_id", [1, 100, 250, 500])
    def test_get_various_comments(self, client, comment_id):
        resp = client.get(f"/comments/{comment_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == comment_id


class TestCommentsFilter:
    @pytest.mark.filter
    def test_filter_comments_by_postid(self, client):
        resp = client.get("/comments", params={"postId": 1})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert all(c["postId"] == 1 for c in data)

    @pytest.mark.filter
    def test_filter_comments_by_postid_count(self, client):
        resp = client.get("/comments", params={"postId": 1})
        data = resp.json()
        assert len(data) == 5, "Each post should have 5 comments"

    @pytest.mark.filter
    @pytest.mark.parametrize("post_id", [1, 10, 50, 100])
    def test_each_post_has_5_comments(self, client, post_id):
        resp = client.get("/comments", params={"postId": post_id})
        data = resp.json()
        assert len(data) == 5, f"Post {post_id} should have exactly 5 comments"

    @pytest.mark.filter
    def test_filter_comments_no_results(self, client):
        resp = client.get("/comments", params={"postId": 9999})
        assert_status(resp, 200)
        data = resp.json()
        assert data == []


class TestCommentsCRUD:
    @pytest.mark.crud
    def test_create_comment(self, client):
        payload = {
            "postId": 1,
            "name": "Test Comment",
            "email": "test@example.com",
            "body": "This is a test comment body",
        }
        resp = client.post("/comments", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["name"] == payload["name"]
        assert data["email"] == payload["email"]
        assert "id" in data

    @pytest.mark.crud
    def test_update_comment_put(self, client):
        payload = {
            "postId": 1,
            "id": 1,
            "name": "Updated Name",
            "email": "updated@example.com",
            "body": "Updated body",
        }
        resp = client.put("/comments/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["name"] == "Updated Name"

    @pytest.mark.crud
    def test_update_comment_patch(self, client):
        payload = {"name": "Patched Name"}
        resp = client.patch("/comments/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["name"] == "Patched Name"

    @pytest.mark.crud
    def test_delete_comment(self, client):
        resp = client.delete("/comments/1")
        assert_status(resp, 200)
        assert resp.json() == {}
