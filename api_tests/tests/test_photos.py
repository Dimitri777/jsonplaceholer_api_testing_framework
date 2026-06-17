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


class TestPhotosGetAll:
    @pytest.mark.smoke
    def test_get_all_photos_status(self, client):
        resp = client.get("/photos")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_photos_count(self, client):
        resp = client.get("/photos")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["photos"]

    @pytest.mark.schema
    def test_get_all_photos_schema(self, client):
        resp = client.get("/photos")
        data = resp.json()
        for photo in data[:5]:
            assert_schema(photo, "photo")

    def test_get_all_photos_content_type(self, client):
        resp = client.get("/photos")
        assert_content_type_json(resp)

    def test_get_all_photos_response_time(self, client):
        resp = client.get("/photos")
        assert_response_time(resp, max_seconds=10.0)

    def test_photos_have_valid_urls(self, client):
        resp = client.get("/photos")
        data = resp.json()
        for photo in data[:10]:
            assert photo["url"].startswith("https://"), f"URL should be https: {photo['url']}"
            assert photo["thumbnailUrl"].startswith("https://"), (
                f"Thumbnail URL should be https: {photo['thumbnailUrl']}"
            )

    def test_photos_reference_valid_albums(self, client):
        resp = client.get("/photos")
        data = resp.json()
        album_ids = {p["albumId"] for p in data}
        assert album_ids == set(range(1, 101)), "Photos should reference albums 1-100"

    def test_each_album_has_50_photos(self, client):
        resp = client.get("/photos")
        data = resp.json()
        from collections import Counter
        counts = Counter(p["albumId"] for p in data)
        for album_id, count in counts.items():
            assert count == 50, f"Album {album_id} should have 50 photos, got {count}"


class TestPhotosGetById:
    @pytest.mark.smoke
    def test_get_photo_by_id(self, client):
        resp = client.get("/photos/1")
        assert_status(resp, 200)

    @pytest.mark.schema
    def test_get_photo_by_id_schema(self, client):
        resp = client.get("/photos/1")
        data = assert_json_object(resp)
        assert_schema(data, "photo")

    def test_get_photo_correct_id(self, client):
        resp = client.get("/photos/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_photo_not_found(self, client):
        resp = client.get("/photos/9999")
        assert_status(resp, 404)

    @pytest.mark.parametrize("photo_id", [1, 1000, 2500, 5000])
    def test_get_various_photos(self, client, photo_id):
        resp = client.get(f"/photos/{photo_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == photo_id


class TestPhotosFilter:
    @pytest.mark.filter
    def test_filter_photos_by_albumid(self, client):
        resp = client.get("/photos", params={"albumId": 1})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert all(p["albumId"] == 1 for p in data)

    @pytest.mark.filter
    def test_filter_photos_by_albumid_count(self, client):
        resp = client.get("/photos", params={"albumId": 1})
        data = resp.json()
        assert len(data) == 50, "Album 1 should have 50 photos"

    @pytest.mark.filter
    def test_filter_photos_no_results(self, client):
        resp = client.get("/photos", params={"albumId": 9999})
        assert_status(resp, 200)
        assert resp.json() == []


class TestPhotosCRUD:
    @pytest.mark.crud
    def test_create_photo(self, client):
        payload = {
            "albumId": 1,
            "title": "Test Photo",
            "url": "https://via.placeholder.com/600/test",
            "thumbnailUrl": "https://via.placeholder.com/150/test",
        }
        resp = client.post("/photos", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["title"] == payload["title"]
        assert data["albumId"] == payload["albumId"]
        assert "id" in data

    @pytest.mark.crud
    def test_update_photo_put(self, client):
        payload = {
            "albumId": 1,
            "id": 1,
            "title": "Updated Photo",
            "url": "https://via.placeholder.com/600/updated",
            "thumbnailUrl": "https://via.placeholder.com/150/updated",
        }
        resp = client.put("/photos/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["title"] == "Updated Photo"

    @pytest.mark.crud
    def test_update_photo_patch(self, client):
        payload = {"title": "Patched Photo"}
        resp = client.patch("/photos/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["title"] == "Patched Photo"

    @pytest.mark.crud
    def test_delete_photo(self, client):
        resp = client.delete("/photos/1")
        assert_status(resp, 200)
        assert resp.json() == {}
