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


class TestAlbumsGetAll:
    @pytest.mark.smoke
    def test_get_all_albums_status(self, client):
        resp = client.get("/albums")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_albums_count(self, client):
        resp = client.get("/albums")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["albums"]

    @pytest.mark.schema
    def test_get_all_albums_schema(self, client):
        resp = client.get("/albums")
        data = resp.json()
        for album in data[:5]:
            assert_schema(album, "album")

    def test_get_all_albums_content_type(self, client):
        resp = client.get("/albums")
        assert_content_type_json(resp)

    def test_get_all_albums_response_time(self, client):
        resp = client.get("/albums")
        assert_response_time(resp, max_seconds=5.0)

    def test_albums_userid_range(self, client):
        resp = client.get("/albums")
        data = resp.json()
        user_ids = {a["userId"] for a in data}
        assert user_ids == set(range(1, 11)), "Albums should belong to users 1-10"

    def test_each_user_has_10_albums(self, client):
        resp = client.get("/albums")
        data = resp.json()
        from collections import Counter
        counts = Counter(a["userId"] for a in data)
        for user_id, count in counts.items():
            assert count == 10, f"User {user_id} should have 10 albums, got {count}"


class TestAlbumsGetById:
    @pytest.mark.smoke
    def test_get_album_by_id(self, client):
        resp = client.get("/albums/1")
        assert_status(resp, 200)

    @pytest.mark.schema
    def test_get_album_by_id_schema(self, client):
        resp = client.get("/albums/1")
        data = assert_json_object(resp)
        assert_schema(data, "album")

    def test_get_album_correct_id(self, client):
        resp = client.get("/albums/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_album_not_found(self, client):
        resp = client.get("/albums/9999")
        assert_status(resp, 404)

    @pytest.mark.parametrize("album_id", [1, 25, 50, 75, 100])
    def test_get_various_albums(self, client, album_id):
        resp = client.get(f"/albums/{album_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == album_id


class TestAlbumsFilter:
    @pytest.mark.filter
    def test_filter_albums_by_userid(self, client):
        resp = client.get("/albums", params={"userId": 1})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert all(a["userId"] == 1 for a in data)

    @pytest.mark.filter
    def test_filter_albums_by_userid_count(self, client):
        resp = client.get("/albums", params={"userId": 1})
        data = resp.json()
        assert len(data) == 10, "User 1 should have 10 albums"

    @pytest.mark.filter
    def test_filter_albums_no_results(self, client):
        resp = client.get("/albums", params={"userId": 999})
        assert_status(resp, 200)
        assert resp.json() == []


class TestAlbumsCRUD:
    @pytest.mark.crud
    def test_create_album(self, client):
        payload = {"userId": 1, "title": "New Test Album"}
        resp = client.post("/albums", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["title"] == payload["title"]
        assert data["userId"] == payload["userId"]
        assert "id" in data

    @pytest.mark.crud
    def test_update_album_put(self, client):
        payload = {"userId": 1, "id": 1, "title": "Updated Album Title"}
        resp = client.put("/albums/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["title"] == "Updated Album Title"

    @pytest.mark.crud
    def test_update_album_patch(self, client):
        payload = {"title": "Patched Album"}
        resp = client.patch("/albums/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["title"] == "Patched Album"

    @pytest.mark.crud
    def test_delete_album(self, client):
        resp = client.delete("/albums/1")
        assert_status(resp, 200)
        assert resp.json() == {}
