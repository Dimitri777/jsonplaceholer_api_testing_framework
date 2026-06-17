import jsonschema
import requests
from config import SCHEMAS


def assert_status(response: requests.Response, expected: int):
    assert response.status_code == expected, (
        f"Expected HTTP {expected}, got {response.status_code}. "
        f"URL: {response.url} | Body: {response.text[:200]}"
    )


def assert_json_list(response: requests.Response, min_length: int = 1) -> list:
    data = response.json()
    assert isinstance(data, list), f"Expected a JSON array, got {type(data).__name__}"
    assert len(data) >= min_length, f"Expected at least {min_length} items, got {len(data)}"
    return data


def assert_json_object(response: requests.Response) -> dict:
    data = response.json()
    assert isinstance(data, dict), f"Expected a JSON object, got {type(data).__name__}"
    return data


def assert_schema(data: dict, schema_name: str):
    schema = SCHEMAS.get(schema_name)
    assert schema is not None, f"Unknown schema: {schema_name}"
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as e:
        raise AssertionError(f"Schema validation failed for '{schema_name}': {e.message}")


def assert_content_type_json(response: requests.Response):
    ct = response.headers.get("Content-Type", "")
    assert "application/json" in ct, f"Expected Content-Type application/json, got: {ct}"


def assert_response_time(response: requests.Response, max_seconds: float = 3.0):
    elapsed = response.elapsed.total_seconds()
    assert elapsed <= max_seconds, (
        f"Response took {elapsed:.2f}s, exceeding limit of {max_seconds}s. URL: {response.url}"
    )
