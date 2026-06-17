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


class TestTodosGetAll:
    @pytest.mark.smoke
    def test_get_all_todos_status(self, client):
        resp = client.get("/todos")
        assert_status(resp, 200)

    @pytest.mark.smoke
    def test_get_all_todos_count(self, client):
        resp = client.get("/todos")
        data = assert_json_list(resp)
        assert len(data) == RESOURCE_COUNTS["todos"]

    @pytest.mark.schema
    def test_get_all_todos_schema(self, client):
        resp = client.get("/todos")
        data = resp.json()
        for todo in data[:5]:
            assert_schema(todo, "todo")

    def test_get_all_todos_content_type(self, client):
        resp = client.get("/todos")
        assert_content_type_json(resp)

    def test_get_all_todos_response_time(self, client):
        resp = client.get("/todos")
        assert_response_time(resp, max_seconds=5.0)

    def test_todos_completed_is_boolean(self, client):
        resp = client.get("/todos")
        data = resp.json()
        for todo in data:
            assert isinstance(todo["completed"], bool), (
                f"Todo {todo['id']} completed field is not boolean"
            )

    def test_todos_have_both_states(self, client):
        resp = client.get("/todos")
        data = resp.json()
        completed_values = {t["completed"] for t in data}
        assert True in completed_values, "There should be some completed todos"
        assert False in completed_values, "There should be some incomplete todos"

    def test_todos_userid_range(self, client):
        resp = client.get("/todos")
        data = resp.json()
        user_ids = {t["userId"] for t in data}
        assert user_ids == set(range(1, 11)), "Todos should belong to users 1-10"

    def test_each_user_has_20_todos(self, client):
        resp = client.get("/todos")
        data = resp.json()
        from collections import Counter
        counts = Counter(t["userId"] for t in data)
        for user_id, count in counts.items():
            assert count == 20, f"User {user_id} should have 20 todos, got {count}"


class TestTodosGetById:
    @pytest.mark.smoke
    def test_get_todo_by_id(self, client):
        resp = client.get("/todos/1")
        assert_status(resp, 200)

    @pytest.mark.schema
    def test_get_todo_by_id_schema(self, client):
        resp = client.get("/todos/1")
        data = assert_json_object(resp)
        assert_schema(data, "todo")

    def test_get_todo_correct_id(self, client):
        resp = client.get("/todos/1")
        data = resp.json()
        assert data["id"] == 1

    def test_get_todo_not_found(self, client):
        resp = client.get("/todos/9999")
        assert_status(resp, 404)

    @pytest.mark.parametrize("todo_id", [1, 50, 100, 150, 200])
    def test_get_various_todos(self, client, todo_id):
        resp = client.get(f"/todos/{todo_id}")
        assert_status(resp, 200)
        data = resp.json()
        assert data["id"] == todo_id


class TestTodosFilter:
    @pytest.mark.filter
    def test_filter_todos_by_userid(self, client):
        resp = client.get("/todos", params={"userId": 1})
        assert_status(resp, 200)
        data = assert_json_list(resp)
        assert all(t["userId"] == 1 for t in data)

    @pytest.mark.filter
    def test_filter_todos_by_userid_count(self, client):
        resp = client.get("/todos", params={"userId": 1})
        data = resp.json()
        assert len(data) == 20, "User 1 should have 20 todos"

    @pytest.mark.filter
    def test_filter_todos_by_completed_true(self, client):
        resp = client.get("/todos", params={"completed": "true"})
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) > 0
        assert all(t["completed"] is True for t in data)

    @pytest.mark.filter
    def test_filter_todos_by_completed_false(self, client):
        resp = client.get("/todos", params={"completed": "false"})
        assert_status(resp, 200)
        data = resp.json()
        assert len(data) > 0
        assert all(t["completed"] is False for t in data)

    @pytest.mark.filter
    def test_filter_todos_completed_true_plus_false_equals_total(self, client):
        done = client.get("/todos", params={"completed": "true"}).json()
        not_done = client.get("/todos", params={"completed": "false"}).json()
        assert len(done) + len(not_done) == RESOURCE_COUNTS["todos"]

    @pytest.mark.filter
    def test_filter_todos_no_results(self, client):
        resp = client.get("/todos", params={"userId": 999})
        assert_status(resp, 200)
        assert resp.json() == []


class TestTodosCRUD:
    @pytest.mark.crud
    def test_create_todo(self, client):
        payload = {"userId": 1, "title": "Buy groceries", "completed": False}
        resp = client.post("/todos", json=payload)
        assert_status(resp, 201)
        data = assert_json_object(resp)
        assert data["title"] == payload["title"]
        assert data["completed"] is False
        assert "id" in data

    @pytest.mark.crud
    def test_create_completed_todo(self, client):
        payload = {"userId": 1, "title": "Already done", "completed": True}
        resp = client.post("/todos", json=payload)
        assert_status(resp, 201)
        data = resp.json()
        assert data["completed"] is True

    @pytest.mark.crud
    def test_update_todo_put(self, client):
        payload = {"userId": 1, "id": 1, "title": "Updated todo", "completed": True}
        resp = client.put("/todos/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["title"] == "Updated todo"
        assert data["completed"] is True

    @pytest.mark.crud
    def test_update_todo_patch_complete(self, client):
        payload = {"completed": True}
        resp = client.patch("/todos/1", json=payload)
        assert_status(resp, 200)
        data = resp.json()
        assert data["completed"] is True

    @pytest.mark.crud
    def test_delete_todo(self, client):
        resp = client.delete("/todos/1")
        assert_status(resp, 200)
        assert resp.json() == {}
