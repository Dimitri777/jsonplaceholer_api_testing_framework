JSONPlaceholder API Test Automation Framework
A comprehensive Python test automation framework for JSONPlaceholder — a free, public REST API used for testing and prototyping.

Overview
This framework covers all 6 resources and 210 tests across every route the API exposes, including full CRUD operations, query-parameter filtering, nested resource relationships, schema validation, and response-time checks.

Resource	Endpoint	Count
Posts	/posts	100
Comments	/comments	500
Albums	/albums	100
Photos	/photos	5000
Todos	/todos	200
Users	/users	10
Project Structure
api_tests/
├── config.py                    # Base URL, resource counts, JSON schemas
├── api_client.py                # Reusable HTTP client (GET/POST/PUT/PATCH/DELETE)
├── conftest.py                  # Shared pytest fixtures
├── pytest.ini                   # Pytest configuration and custom markers
├── requirements.txt             # Python dependencies
├── run_tests.sh                 # CLI runner with flag shortcuts
└── tests/
    ├── test_posts.py            # 37 tests
    ├── test_comments.py         # 20 tests
    ├── test_albums.py           # 20 tests
    ├── test_photos.py           # 20 tests
    ├── test_todos.py            # 27 tests
    ├── test_users.py            # 23 tests
    └── test_nested_resources.py # 26 tests — nested routes & relational checks

Requirements
Python 3.11+
pip
Installation
cd api_tests
pip install -r requirements.txt

Running Tests
Run everything
python3 -m pytest

By marker (category)
Command	What it runs
python3 -m pytest -m smoke	Critical happy-path tests (~1s)
python3 -m pytest -m crud	Create, read, update, delete tests
python3 -m pytest -m schema	JSON schema validation tests
python3 -m pytest -m filter	Query-parameter filtering tests
python3 -m pytest -m nested	Nested resource route tests
By resource
python3 -m pytest tests/test_posts.py -v
python3 -m pytest tests/test_users.py -v
python3 -m pytest tests/test_todos.py -v

Using the shell script
chmod +x run_tests.sh
./run_tests.sh              # all tests
./run_tests.sh --smoke      # smoke only
./run_tests.sh --crud       # CRUD only
./run_tests.sh --html       # generate HTML report → report.html
./run_tests.sh --parallel   # run tests in parallel (faster)
./run_tests.sh --failfast   # stop on first failure

Generate an HTML report
python3 -m pytest --html=report.html --self-contained-html

Run tests in parallel
python3 -m pytest -n auto

What's Tested
✅ Status Codes
Verifies correct HTTP status codes (200, 201, 404) for every resource on every method.

✅ JSON Schema Validation
Every response is validated against a strict schema — field names, types, and required properties are all checked.

✅ CRUD Operations
Full GET, POST, PUT, PATCH, and DELETE coverage for all 6 resources.

✅ Query Parameter Filtering
Tests ?userId=, ?postId=, ?albumId=, ?completed=true/false and verifies correct filtering behaviour and empty results for unknown values.

✅ Nested Resource Routes
All relational routes are tested:

GET /posts/{id}/comments
GET /albums/{id}/photos
GET /users/{id}/posts
GET /users/{id}/albums
GET /users/{id}/todos
Results are cross-validated against the equivalent query-parameter filter.

✅ Data Integrity
Total record counts match (100 posts, 500 comments, 5000 photos, etc.)
Each user has exactly 10 posts, 10 albums, and 20 todos
Each post has exactly 5 comments
Each album has exactly 50 photos
User emails and usernames are unique
Post IDs are sequential (1–100)
✅ Response Time
All endpoints are checked to respond within an acceptable time threshold.

✅ Content-Type Headers
Responses are verified to return application/json.

Test Markers
Marker	Description
smoke	Fast, critical-path tests — run these first
crud	Create / update / delete operations
schema	Response schema validation
filter	Query-parameter filtering
nested	Nested resource relationships
Run any combination with -m:

python3 -m pytest -m "smoke or crud"
python3 -m pytest -m "schema and not nested"

Configuration
Edit config.py to change the base URL or expected record counts:

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT  = 10  # seconds per request

API Client
api_client.py provides a thin wrapper around requests.Session — all tests use it instead of calling requests directly:

from api_client import APIClient
client = APIClient()
resp = client.get("/posts/1")
resp = client.post("/posts", json={"title": "Hello", "body": "World", "userId": 1})
resp = client.patch("/posts/1", json={"title": "Updated"})
resp = client.delete("/posts/1")

Example Output
============================= test session starts ==============================
collected 210 items
tests/test_albums.py ...............                                     [ 7%]
tests/test_comments.py ....................                               [17%]
tests/test_nested_resources.py ..........................                 [29%]
tests/test_photos.py ....................                                 [39%]
tests/test_posts.py .....................................                  [56%]
tests/test_todos.py ...........................                            [69%]
tests/test_users.py .......................                                [80%]
===================== 210 passed in 42.31s =====================================

License
This project is open source and available under the MIT License.
