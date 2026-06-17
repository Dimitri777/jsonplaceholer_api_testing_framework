import pytest
from utils.validators import (
    assert_status,
    assert_json_list,
    assert_schema,
    assert_content_type_json,
)


class TestPostComments:
    @pytest.mark.nested
    @pytest.mark.smoke
    def test_get_comments_for_post(self, client):
        resp = client.get("/posts/1/comments")
        assert_status(resp, 200)

    @pytest.mark.nested
    def test_get_comments_for_post_returns_list(self, client):
        resp = client.get("/posts/1/comments")
        data = assert_json_list(resp)
        assert len(data) == 5, "Post 1 should have 5 comments"

    @pytest.mark.nested
    def test_get_comments_for_post_all_belong_to_post(self, client):
        resp = client.get("/posts/1/comments")
        data = resp.json()
        assert all(c["postId"] == 1 for c in data)

    @pytest.mark.nested
    @pytest.mark.schema
    def test_get_comments_for_post_schema(self, client):
        resp = client.get("/posts/1/comments")
        data = resp.json()
        for comment in data:
            assert_schema(comment, "comment")

    @pytest.mark.nested
    def test_get_comments_for_post_content_type(self, client):
        resp = client.get("/posts/1/comments")
        assert_content_type_json(resp)

    @pytest.mark.nested
    def test_nested_comments_matches_query_param_filter(self, client):
        nested = client.get("/posts/1/comments").json()
        filtered = client.get("/comments", params={"postId": 1}).json()
        assert len(nested) == len(filtered)
        nested_ids = sorted(c["id"] for c in nested)
        filtered_ids = sorted(c["id"] for c in filtered)
        assert nested_ids == filtered_ids

    @pytest.mark.nested
    @pytest.mark.parametrize("post_id", [1, 10, 50, 100])
    def test_multiple_posts_have_nested_comments(self, client, post_id):
        resp = client.get(f"/posts/{post_id}/comments")
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) == 5


class TestAlbumPhotos:
    @pytest.mark.nested
    @pytest.mark.smoke
    def test_get_photos_for_album(self, client):
        resp = client.get("/albums/1/photos")
        assert_status(resp, 200)

    @pytest.mark.nested
    def test_get_photos_for_album_count(self, client):
        resp = client.get("/albums/1/photos")
        data = assert_json_list(resp)
        assert len(data) == 50, "Album 1 should have 50 photos"

    @pytest.mark.nested
    def test_get_photos_for_album_all_belong_to_album(self, client):
        resp = client.get("/albums/1/photos")
        data = resp.json()
        assert all(p["albumId"] == 1 for p in data)

    @pytest.mark.nested
    @pytest.mark.schema
    def test_get_photos_for_album_schema(self, client):
        resp = client.get("/albums/1/photos")
        data = resp.json()
        for photo in data[:5]:
            assert_schema(photo, "photo")

    @pytest.mark.nested
    def test_nested_photos_matches_query_param_filter(self, client):
        nested = client.get("/albums/1/photos").json()
        filtered = client.get("/photos", params={"albumId": 1}).json()
        assert len(nested) == len(filtered)

    @pytest.mark.nested
    @pytest.mark.parametrize("album_id", [1, 10, 50, 100])
    def test_multiple_albums_have_nested_photos(self, client, album_id):
        resp = client.get(f"/albums/{album_id}/photos")
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) == 50


class TestUserResources:
    @pytest.mark.nested
    @pytest.mark.smoke
    def test_get_posts_for_user(self, client):
        resp = client.get("/users/1/posts")
        assert_status(resp, 200)

    @pytest.mark.nested
    def test_get_posts_for_user_count(self, client):
        resp = client.get("/users/1/posts")
        data = assert_json_list(resp)
        assert len(data) == 10

    @pytest.mark.nested
    def test_get_posts_for_user_all_belong_to_user(self, client):
        resp = client.get("/users/1/posts")
        data = resp.json()
        assert all(p["userId"] == 1 for p in data)

    @pytest.mark.nested
    def test_nested_user_posts_matches_filter(self, client):
        nested = client.get("/users/1/posts").json()
        filtered = client.get("/posts", params={"userId": 1}).json()
        assert len(nested) == len(filtered)

    @pytest.mark.nested
    @pytest.mark.smoke
    def test_get_albums_for_user(self, client):
        resp = client.get("/users/1/albums")
        assert_status(resp, 200)

    @pytest.mark.nested
    def test_get_albums_for_user_count(self, client):
        resp = client.get("/users/1/albums")
        data = assert_json_list(resp)
        assert len(data) == 10

    @pytest.mark.nested
    def test_get_albums_for_user_all_belong_to_user(self, client):
        resp = client.get("/users/1/albums")
        data = resp.json()
        assert all(a["userId"] == 1 for a in data)

    @pytest.mark.nested
    @pytest.mark.smoke
    def test_get_todos_for_user(self, client):
        resp = client.get("/users/1/todos")
        assert_status(resp, 200)

    @pytest.mark.nested
    def test_get_todos_for_user_count(self, client):
        resp = client.get("/users/1/todos")
        data = assert_json_list(resp)
        assert len(data) == 20

    @pytest.mark.nested
    def test_get_todos_for_user_all_belong_to_user(self, client):
        resp = client.get("/users/1/todos")
        data = resp.json()
        assert all(t["userId"] == 1 for t in data)

    @pytest.mark.nested
    @pytest.mark.parametrize("user_id", range(1, 11))
    def test_all_users_have_nested_posts(self, client, user_id):
        resp = client.get(f"/users/{user_id}/posts")
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) == 10
